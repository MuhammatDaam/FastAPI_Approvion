from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db
from app.models.fournisseur import Fournisseur
from app.models.user import User
from app.schemas.fournisseur import FournisseurCreate, FournisseurUpdate, FournisseurResponse
from app.core.dependencies import get_current_user

router = APIRouter(
    prefix="/api/fournisseurs",
    tags=["Fournisseurs"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "",
    response_model=FournisseurResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un nouveau fournisseur",
)
def create_fournisseur(
    data: FournisseurCreate,
    db: Session = Depends(get_db),
):
    fournisseur = Fournisseur(**data.model_dump())
    db.add(fournisseur)
    db.commit()
    db.refresh(fournisseur)
    return fournisseur


@router.get(
    "",
    response_model=List[FournisseurResponse],
    summary="Lister tous les fournisseurs",
)
def list_fournisseurs(db: Session = Depends(get_db)):
    return db.query(Fournisseur).all()


@router.get(
    "/{id}",
    response_model=FournisseurResponse,
    summary="Récupérer un fournisseur par son identifiant",
)
def get_fournisseur(id: int, db: Session = Depends(get_db)):
    fournisseur = db.query(Fournisseur).filter(Fournisseur.id == id).first()
    if not fournisseur:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Fournisseur avec l'id {id} introuvable.",
        )
    return fournisseur


@router.put(
    "/{id}",
    response_model=FournisseurResponse,
    summary="Modifier un fournisseur",
)
def update_fournisseur(
    id: int,
    data: FournisseurUpdate,
    db: Session = Depends(get_db),
):
    fournisseur = db.query(Fournisseur).filter(Fournisseur.id == id).first()
    if not fournisseur:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Fournisseur avec l'id {id} introuvable.",
        )

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(fournisseur, field, value)

    db.commit()
    db.refresh(fournisseur)
    return fournisseur


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un fournisseur",
)
def delete_fournisseur(id: int, db: Session = Depends(get_db)):
    fournisseur = db.query(Fournisseur).filter(Fournisseur.id == id).first()
    if not fournisseur:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Fournisseur avec l'id {id} introuvable.",
        )
    db.delete(fournisseur)
    db.commit()
