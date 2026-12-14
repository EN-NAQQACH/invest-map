from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.services.ai_assistant import ai_assistant_service
from app.routers.auth import get_current_user

router = APIRouter(prefix="/assistant", tags=["Assistant Investisseur"])

class AskQuestionRequest(BaseModel):
    project_id: str
    question: str = Field(max_length=800)

@router.post("/ask")
def ask_question(
    data: AskQuestionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not data.question.strip():
        raise HTTPException(status_code=400, detail="La question ne peut pas être vide.")

    return ai_assistant_service.answer_question(
        db=db,
        user=current_user,
        project_id=data.project_id,
        question=data.question.strip()
    )

@router.get("/sample-questions/{project_id}")
def get_sample_questions(project_id: str):
    return [
        {
            "id": "amount",
            "question": "Quel montant ce projet recherche-t-il ?",
            "category": "Besoin de financement"
        },
        {
            "id": "technology",
            "question": "Quelle solution propose ce projet ?",
            "category": "Solution"
        },
        {
            "id": "team",
            "question": "Qui sont les fondateurs de ce projet ?",
            "category": "Équipe fondatrice"
        },
        {
            "id": "missing_test",
            "question": "Quelles informations manquent dans le dossier ?",
            "category": "Dossier"
        }
    ]
