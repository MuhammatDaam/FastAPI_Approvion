from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.approvisionnement import Approvisionnement
from app.models.fournisseur import Fournisseur
from app.models.produit import Produit
from app.schemas.approvisionnement import ApprovCreate, ApprovUpdate, ApprovResponse
from app.core.dependencies import get_current_user

router = APIRouter(
    prefix="/api/approvisionnements",
    tags=["Approvisionnements"],
    dependencies=[Depends(get_current_user)],
)


def _get_or_404(db: Session, model, id: int, label: str):
    obj = db.query(model).filter(model.id == id).first()
    if not obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{label} avec l'id {id} introuvable.",
        )
    return obj


@router.post(
    "",
    response_model=ApprovResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Enregistrer un approvisionnement (met à jour le stock automatiquement)",
)
def create_approvisionnement(
    data: ApprovCreate,
    db: Session = Depends(get_db),
):
    _get_or_404(db, Fournisseur, data.fournisseur_id, "Fournisseur")
    produit = _get_or_404(db, Produit, data.produit_id, "Produit")

    approv = Approvisionnement(**data.model_dump())
    db.add(approv)

    # Mise à jour automatique du stock
    produit.quantite_stock += data.quantite

    db.commit()
    db.refresh(approv)
    return approv


@router.get(
    "",
    response_model=List[ApprovResponse],
    summary="Lister tous les approvisionnements",
)
def list_approvisionnements(db: Session = Depends(get_db)):
    return db.query(Approvisionnement).all()


@router.get(
    "/{id}",
    response_model=ApprovResponse,
    summary="Récupérer un approvisionnement par son identifiant",
)
def get_approvisionnement(id: int, db: Session = Depends(get_db)):
    return _get_or_404(db, Approvisionnement, id, "Approvisionnement")


@router.put(
    "/{id}",
    response_model=ApprovResponse,
    summary="Modifier un approvisionnement",
    description=(
        "⚠️ La modification de la quantité ajuste automatiquement "
        "le stock du produit concerné (annule l'ancien écart, applique le nouveau)."
    ),
)
def update_approvisionnement(
    id: int,
    data: ApprovUpdate,
    db: Session = Depends(get_db),
):
    approv = _get_or_404(db, Approvisionnement, id, "Approvisionnement")
    produit = approv.produit

    # Si la quantité change, on ajuste le stock
    if data.quantite is not None and data.quantite != approv.quantite:
        diff = data.quantite - approv.quantite
        new_stock = produit.quantite_stock + diff
        if new_stock < 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f"Modification impossible : le stock deviendrait négatif ({new_stock}). "
                    f"Stock actuel : {produit.quantite_stock}."
                ),
            )
        produit.quantite_stock = new_stock

    # Si le produit change, on transfère le stock
    if data.produit_id is not None and data.produit_id != approv.produit_id:
        nouveau_produit = _get_or_404(db, Produit, data.produit_id, "Produit")
        produit.quantite_stock -= approv.quantite  # rollback sur l'ancien
        nouveau_produit.quantite_stock += (data.quantite or approv.quantite)

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(approv, field, value)

    db.commit()
    db.refresh(approv)
    return approv


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un approvisionnement",
    description="La suppression annule automatiquement l'impact sur le stock du produit.",
)
def delete_approvisionnement(id: int, db: Session = Depends(get_db)):
    approv = _get_or_404(db, Approvisionnement, id, "Approvisionnement")

    # Rollback stock
    approv.produit.quantite_stock -= approv.quantite

    db.delete(approv)
    db.commit()
