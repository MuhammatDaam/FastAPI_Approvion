from pydantic import BaseModel


class FournisseurCreate(BaseModel):
    nom: str
    telephone: str
    adresse: str


class FournisseurUpdate(BaseModel):
    nom: str | None = None
    telephone: str | None = None
    adresse: str | None = None


class FournisseurResponse(BaseModel):
    id: int
    nom: str
    telephone: str
    adresse: str

    model_config = {"from_attributes": True}
