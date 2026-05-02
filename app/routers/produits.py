from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.produit import Produit
from app.schemas.produit import ProduitUpdate, ProduitResponse, StockUpdateRequest
from app.services.cloudinary_service import upload_image
from app.core.dependencies import get_current_user

router = APIRouter(
    prefix="/api/produits",
    tags=["Produits"],
    dependencies=[Depends(get_current_user)],
)


@router.post(
    "",
    response_model=ProduitResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un produit avec upload d'image sur Cloudinary",
)
async def create_produit(
    libelle: str = Form(...),
    prix_unitaire: float = Form(...),
    quantite_stock: int = Form(0),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    image_url = None
    if image:
        image_url = await upload_image(image)

    produit = Produit(
        libelle=libelle,
        prix_unitaire=prix_unitaire,
        quantite_stock=quantite_stock,
        image_url=image_url,
    )
    db.add(produit)
    db.commit()
    db.refresh(produit)
    return produit


@router.get(
    "",
    response_model=List[ProduitResponse],
    summary="Lister tous les produits",
)
def list_produits(db: Session = Depends(get_db)):
    return db.query(Produit).all()


@router.get(
    "/{id}",
    response_model=ProduitResponse,
    summary="Récupérer un produit par son identifiant",
)
def get_produit(id: int, db: Session = Depends(get_db)):
    produit = db.query(Produit).filter(Produit.id == id).first()
    if not produit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'id {id} introuvable.",
        )
    return produit


@router.put(
    "/{id}",
    response_model=ProduitResponse,
    summary="Modifier les informations d'un produit",
)
def update_produit(
    id: int,
    data: ProduitUpdate,
    db: Session = Depends(get_db),
):
    produit = db.query(Produit).filter(Produit.id == id).first()
    if not produit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'id {id} introuvable.",
        )

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(produit, field, value)

    db.commit()
    db.refresh(produit)
    return produit


@router.delete(
    "/{id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un produit",
)
def delete_produit(id: int, db: Session = Depends(get_db)):
    produit = db.query(Produit).filter(Produit.id == id).first()
    if not produit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'id {id} introuvable.",
        )
    db.delete(produit)
    db.commit()


@router.patch(
    "/{id}/increment",
    response_model=ProduitResponse,
    summary="Incrémenter la quantité en stock",
)
def increment_stock(
    id: int,
    body: StockUpdateRequest,
    db: Session = Depends(get_db),
):
    if body.quantite <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La quantité doit être un entier positif.",
        )

    produit = db.query(Produit).filter(Produit.id == id).first()
    if not produit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'id {id} introuvable.",
        )

    produit.quantite_stock += body.quantite
    db.commit()
    db.refresh(produit)
    return produit


@router.patch(
    "/{id}/decrement",
    response_model=ProduitResponse,
    summary="Décrémenter la quantité en stock",
)
def decrement_stock(
    id: int,
    body: StockUpdateRequest,
    db: Session = Depends(get_db),
):
    if body.quantite <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La quantité doit être un entier positif.",
        )

    produit = db.query(Produit).filter(Produit.id == id).first()
    if not produit:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Produit avec l'id {id} introuvable.",
        )

    if body.quantite > produit.quantite_stock:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                f"Stock insuffisant. Stock actuel : {produit.quantite_stock}, "
                f"quantité demandée : {body.quantite}."
            ),
        )

    produit.quantite_stock -= body.quantite
    db.commit()
    db.refresh(produit)
    return produit
