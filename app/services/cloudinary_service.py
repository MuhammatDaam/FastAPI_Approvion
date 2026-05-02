import cloudinary
import cloudinary.uploader
from fastapi import UploadFile, HTTPException, status

from app.core import settings

cloudinary.config(
    cloud_name=settings.CLOUDINARY_CLOUD_NAME,
    api_key=settings.CLOUDINARY_API_KEY,
    api_secret=settings.CLOUDINARY_API_SECRET,
)

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}


async def upload_image(file: UploadFile) -> str:
    """Upload une image sur Cloudinary et retourne l'URL publique."""
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Type de fichier non supporté : {file.content_type}. Utilisez JPEG, PNG, WEBP ou GIF.",
        )

    contents = await file.read()

    try:
        result = cloudinary.uploader.upload(
            contents,
            folder="approvisionnement/produits",
            resource_type="image",
        )
        return result["secure_url"]
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erreur lors de l'upload sur Cloudinary : {str(e)}",
        )
