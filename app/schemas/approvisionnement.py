from pydantic import BaseModel
from datetime import date
from typing import Optional

from app.schemas.fournisseur import FournisseurResponse
from app.schemas.produit import ProduitResponse


class ApprovCreate(BaseModel):
    date: date
    quantite: int
    fournisseur_id: int
    produit_id: int


class ApprovUpdate(BaseModel):
    date: Optional[date] = None
    quantite: Optional[int] = None
    fournisseur_id: Optional[int] = None
    produit_id: Optional[int] = None


class ApprovResponse(BaseModel):
    id: int
    date: date
    quantite: int
    fournisseur_id: int
    produit_id: int
    fournisseur: FournisseurResponse
    produit: ProduitResponse

    model_config = {"from_attributes": True}
