from sqlalchemy import Column, Integer, String, Float
from sqlalchemy.orm import relationship
from app.database import Base


class Produit(Base):
    __tablename__ = "produits"

    id = Column(Integer, primary_key=True, index=True)
    libelle = Column(String, nullable=False)
    prix_unitaire = Column(Float, nullable=False)
    quantite_stock = Column(Integer, nullable=False, default=0)
    image_url = Column(String, nullable=True)

    approvisionnements = relationship(
        "Approvisionnement", back_populates="produit", cascade="all, delete-orphan"
    )
