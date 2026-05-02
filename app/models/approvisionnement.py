from sqlalchemy import Column, Integer, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Approvisionnement(Base):
    __tablename__ = "approvisionnements"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    quantite = Column(Integer, nullable=False)
    fournisseur_id = Column(Integer, ForeignKey("fournisseurs.id"), nullable=False)
    produit_id = Column(Integer, ForeignKey("produits.id"), nullable=False)

    fournisseur = relationship("Fournisseur", back_populates="approvisionnements")
    produit = relationship("Produit", back_populates="approvisionnements")
