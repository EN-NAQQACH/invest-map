from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.services.seed_data import seed_database
from app.config import settings

router = APIRouter(prefix="/demo", tags=["Mode Démonstration"])

@router.post("/reset")
def reset_demo_data():
    """
    Réinitialise les données de démonstration dans l'état de référence :
    SmartDrop publié, Argania Bio publié, comptes porteur, investisseur et admin.
    """
    seed_database(force_reset=True)
    return {
        "status": "success",
        "message": "Données de démonstration réinitialisées avec succès.",
        "profiles": {
            "porteur": "porteur@investmap.ma",
            "investisseur": "investisseur@investmap.ma",
            "admin": "admin@investmap.ma"
        }
    }

@router.get("/status")
def get_demo_status():
    return {
        "demo_mode": settings.DEMO_MODE,
        "groq_configured": bool(settings.GROQ_API_KEY),
        "supabase_configured": bool(settings.SUPABASE_URL and settings.SUPABASE_ANON_KEY),
        "environment": settings.ENVIRONMENT,
        "primary_project": "SmartDrop (Fès-Meknès, 800 000 DH)"
    }
