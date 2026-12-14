import json
import uuid
from typing import Optional
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.project import Project
from app.models.document import Document
from app.models.version import ProjectVersion
from app.models.authorization import InvestorAuthorization
from app.models.audit_log import AuditLog
from app.services.storage import storage_service
from app.services.pdf_processor import PDFProcessingPipeline
from app.routers.auth import get_current_user

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_document(
    project_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet introuvable")

    if project.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Seul le porteur peut importer un document pour ce projet.")

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Seuls les fichiers PDF sont acceptés.")

    content = await file.read()
    version = db.query(ProjectVersion).filter(
        ProjectVersion.id == project.current_version_id,
        ProjectVersion.project_id == project.id,
    ).first()
    if not version:
        raise HTTPException(status_code=404, detail="Version du projet introuvable")
    if version.status == "published":
        draft = ProjectVersion(
            id=str(uuid.uuid4()),
            project_id=project.id,
            version_number=version.version_number + 1,
            summary=version.summary,
            detailed_description=version.detailed_description,
            team_description=version.team_description,
            target_amount_dh=version.target_amount_dh,
            stage=version.stage,
            extracted_facts=version.extracted_facts,
            missing_fields=version.missing_fields,
            clarification_questions=version.clarification_questions,
            status="draft",
        )
        db.add(draft)
        project.current_version_id = draft.id
        version = draft
        db.flush()

    file_path, file_size = storage_service.save_document(content, file.filename)

    document = Document(
        id=str(uuid.uuid4()),
        project_id=project.id,
        version_id=version.id,
        file_name=file.filename,
        file_path=file_path,
        file_size_bytes=file_size,
        mime_type="application/pdf",
        processing_status="pending"
    )
    db.add(document)
    db.commit()
    db.refresh(document)

    # Lancement du traitement des 4 étapes (lecture, extraction, résumé, contrôle)
    pipeline = PDFProcessingPipeline(db)
    result = pipeline.process_document(document.id, version.id)

    db.add(AuditLog(
        actor_id=current_user.id,
        action="document_uploaded_and_processed",
        entity_type="document",
        entity_id=document.id,
        details_json=json.dumps({"file_name": file.filename, "pages": result.get("page_count", 0)})
    ))
    db.commit()

    return {
        "document_id": document.id,
        "file_name": document.file_name,
        "processing_status": document.processing_status,
        "page_count": document.page_count,
        "pipeline_result": result
    }

@router.post("/{document_id}/reprocess")
def reprocess_document(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document introuvable")

    project = db.query(Project).filter(Project.id == doc.project_id).first()
    if not project or (project.owner_id != current_user.id and current_user.role != "admin"):
        raise HTTPException(status_code=403, detail="Non autorisé à relancer le traitement")

    pipeline = PDFProcessingPipeline(db)
    result = pipeline.process_document(doc.id, doc.version_id)
    return {"status": "reprocessed", "result": result}

@router.get("/{document_id}/download")
def download_document(
    document_id: str,
    token: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document introuvable")

    project = db.query(Project).filter(Project.id == doc.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet introuvable")

    # Vérification des autorisations
    authorized = False
    if token:
        payload = storage_service.verify_signed_token(token, document_id, "document")
        authorized = True
    elif current_user:
        if current_user.role == "admin" or project.owner_id == current_user.id:
            authorized = True
        elif current_user.role == "investisseur":
            if current_user.investor_status == "validated":
                auth = db.query(InvestorAuthorization).filter(
                    InvestorAuthorization.investor_id == current_user.id,
                    InvestorAuthorization.project_id == project.id,
                    InvestorAuthorization.status == "granted"
                ).first()
                if auth:
                    authorized = True

    if not authorized:
        raise HTTPException(
            status_code=403,
            detail="Accès refusé. Vous devez disposer d'une autorisation pour télécharger ce dossier confidentiel."
        )

    file_path = Path(doc.file_path)
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Fichier physique introuvable sur le serveur")

    return FileResponse(
        path=str(file_path),
        filename=doc.file_name,
        media_type="application/pdf"
    )

@router.get("/{document_id}/signed-link")
def get_signed_download_link(
    document_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document introuvable")

    project = db.query(Project).filter(Project.id == doc.project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Projet introuvable")

    authorized = False
    if current_user.role == "admin" or project.owner_id == current_user.id:
        authorized = True
    elif current_user.role == "investisseur" and current_user.investor_status == "validated":
        auth = db.query(InvestorAuthorization).filter(
            InvestorAuthorization.investor_id == current_user.id,
            InvestorAuthorization.project_id == project.id,
            InvestorAuthorization.status == "granted"
        ).first()
        if auth:
            authorized = True

    if not authorized:
        raise HTTPException(status_code=403, detail="Autorisation requise pour générer un lien sécurisé")

    token = storage_service.generate_signed_token(document_id, "document", current_user.id, expires_in_seconds=3600)
    return {
        "download_url": f"/api/documents/{document_id}/download?token={token}",
        "expires_in_seconds": 3600
    }
