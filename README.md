# 🏪 API Gestion des Approvisionnements — FastAPI

API RESTful développée avec **FastAPI**, **PostgreSQL** et **SQLAlchemy** pour gérer les approvisionnements d'une boutique.

---

## 🏗️ Architecture du projet

```
fastapi-approvisionnement/
├── app/
│   ├── main.py                    # Point d'entrée FastAPI
│   ├── database.py                # Connexion SQLAlchemy + session
│   ├── core/
│   │   ├── __init__.py            # Settings (pydantic-settings)
│   │   ├── security.py            # Hash mot de passe + JWT
│   │   └── dependencies.py        # Guard auth (get_current_user)
│   ├── models/
│   │   ├── user.py                # Modèle User
│   │   ├── fournisseur.py         # Modèle Fournisseur
│   │   ├── produit.py             # Modèle Produit
│   │   └── approvisionnement.py   # Modèle Approvisionnement
│   ├── schemas/
│   │   ├── user.py                # Schémas Pydantic User
│   │   ├── fournisseur.py         # Schémas Pydantic Fournisseur
│   │   ├── produit.py             # Schémas Pydantic Produit
│   │   ├── approvisionnement.py   # Schémas Pydantic Approvisionnement
│   │   └── token.py               # Schéma Token JWT
│   ├── routers/
│   │   ├── auth.py                # POST /api/auth/register & /login
│   │   ├── fournisseurs.py        # CRUD /api/fournisseurs
│   │   ├── produits.py            # CRUD + stock /api/produits
│   │   └── approvisionnements.py  # CRUD /api/approvisionnements
│   └── services/
│       └── cloudinary_service.py  # Upload image → Cloudinary
├── .env.example
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### 1. Cloner et créer l'environnement virtuel

```bash
git clone <repo>
cd fastapi-approvisionnement
python -m venv venv
source venv/bin/activate   # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configurer les variables d'environnement

```bash
cp .env.example .env
# Remplir .env avec vos vraies valeurs
```

```env
DATABASE_URL=postgresql://user:password@localhost:5432/approvisionnement_db
SECRET_KEY=une_cle_secrete_longue_et_aleatoire
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CLOUDINARY_CLOUD_NAME=votre_cloud_name
CLOUDINARY_API_KEY=votre_api_key
CLOUDINARY_API_SECRET=votre_api_secret
```

### 3. Lancer l'API

```bash
uvicorn app.main:app --reload
```

L'API est accessible sur `http://localhost:8000`  
La documentation Swagger : `http://localhost:8000/api-docs`

---

## 📋 Routes de l'API

### 🔐 Authentification

| Méthode | Route | Description |
|---------|-------|-------------|
| POST | `/api/auth/register` | Créer un compte |
| POST | `/api/auth/login` | Se connecter (retourne un token JWT) |

### 👥 Fournisseurs *(authentifié)*

| Méthode | Route | Description |
|---------|-------|-------------|
| POST | `/api/fournisseurs` | Créer un fournisseur |
| GET | `/api/fournisseurs` | Lister tous les fournisseurs |
| GET | `/api/fournisseurs/:id` | Récupérer un fournisseur |
| PUT | `/api/fournisseurs/:id` | Modifier un fournisseur |
| DELETE | `/api/fournisseurs/:id` | Supprimer un fournisseur |

### 📦 Produits *(authentifié)*

| Méthode | Route | Description |
|---------|-------|-------------|
| POST | `/api/produits` | Créer un produit (multipart/form-data + image) |
| GET | `/api/produits` | Lister tous les produits |
| GET | `/api/produits/:id` | Récupérer un produit |
| PUT | `/api/produits/:id` | Modifier un produit |
| DELETE | `/api/produits/:id` | Supprimer un produit |
| PATCH | `/api/produits/:id/increment` | Incrémenter le stock |
| PATCH | `/api/produits/:id/decrement` | Décrémenter le stock |

### 🚚 Approvisionnements *(authentifié)*

| Méthode | Route | Description |
|---------|-------|-------------|
| POST | `/api/approvisionnements` | Créer (met à jour le stock auto) |
| GET | `/api/approvisionnements` | Lister tous |
| GET | `/api/approvisionnements/:id` | Récupérer un approvisionnement |
| PUT | `/api/approvisionnements/:id` | Modifier (ajuste le stock) |
| DELETE | `/api/approvisionnements/:id` | Supprimer (annule l'impact stock) |

---

## 🔒 Authentification

Tous les endpoints (sauf `/api/auth/*`) requièrent un token JWT en header :

```
Authorization: Bearer <votre_token>
```

Dans Swagger (`/api-docs`), cliquez sur **Authorize 🔓** et collez votre token.

---

## 📸 Upload d'image (Cloudinary)

La création d'un produit se fait en `multipart/form-data` :

```bash
curl -X POST http://localhost:8000/api/produits \
  -H "Authorization: Bearer <token>" \
  -F "libelle=Téléphone Samsung" \
  -F "prix_unitaire=150000" \
  -F "quantite_stock=10" \
  -F "image=@/chemin/vers/image.jpg"
```

---

## 🗄️ Migrations (Alembic)

Si vous préférez Alembic aux migrations automatiques :

```bash
alembic init alembic
# Modifier alembic/env.py (voir alembic_setup.py)
alembic revision --autogenerate -m "init"
alembic upgrade head
```
