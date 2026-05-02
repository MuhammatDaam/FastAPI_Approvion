from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import auth, fournisseurs, produits, approvisionnements

# Création automatique des tables au démarrage
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API Gestion des Approvisionnements",
    description=(
        "API RESTful pour gérer les approvisionnements d'une boutique.\n\n"
        "## Entités gérées\n"
        "- **Fournisseurs** : CRUD complet\n"
        "- **Produits** : CRUD + gestion du stock + upload d'image sur Cloudinary\n"
        "- **Approvisionnements** : CRUD + mise à jour automatique du stock\n\n"
        "## Authentification\n"
        "Tous les endpoints (sauf `/api/auth`) requièrent un token JWT.\n"
        "Obtenez-le via `POST /api/auth/login`, puis cliquez sur **Authorize** 🔓."
    ),
    version="1.0.0",
    docs_url="/api-docs",        # Swagger UI
    redoc_url="/api-redoc",      # ReDoc
    openapi_url="/api/openapi.json",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(auth.router)
app.include_router(fournisseurs.router)
app.include_router(produits.router)
app.include_router(approvisionnements.router)


@app.get("/", tags=["Health"])
def root():
    return {
        "message": "API Approvisionnements opérationnelle 🚀",
        "docs": "/api-docs",
    }
