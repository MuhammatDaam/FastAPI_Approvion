from pydantic import BaseModel
from typing import Optional


class ProduitCreate(BaseModel):
    libelle: str
    prix_unitaire: float
    quantite_stock: int = 0


class ProduitUpdate(BaseModel):
    libelle: Optional[str] = None
    prix_unitaire: Optional[float] = None
    quantite_stock: Optional[int] = None


class StockUpdateRequest(BaseModel):
    quantite: int


class ProduitResponse(BaseModel):
    id: int
    libelle: str
    prix_unitaire: float
    quantite_stock: int
    image_url: Optional[str] = None

    model_config = {"from_attributes": True}
