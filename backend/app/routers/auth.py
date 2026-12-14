from datetime import datetime, timezone, timedelta
from typing import Optional
import jwt
from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.config import settings

router = APIRouter(prefix="/auth", tags=["Authentification"])

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class LoginRequest(BaseModel):
    email: str
    password: Optional[str] = None

class RegisterRequest(BaseModel):
    email: str
    password: str
    full_name: str
    role: str  # "investisseur" ou "porteur"
    organization: Optional[str] = None
    bio: Optional[str] = None
    is_mre: Optional[bool] = False
    country_residence: Optional[str] = None
    investment_capacity: Optional[str] = None
    project_title: Optional[str] = None
    project_region: Optional[str] = None
    project_sector: Optional[str] = None

class SwitchUserRequest(BaseModel):
    email: str

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)

def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session non authentifiée. Veuillez vous connecter."
        )
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(status_code=401, detail="Token invalide")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Session expirée ou invalide")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=401, detail="Utilisateur introuvable")
    return user

def get_optional_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> Optional[User]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.split(" ")[1]
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        user_id = payload.get("sub")
        if not user_id:
            return None
        return db.query(User).filter(User.id == user_id).first()
    except jwt.PyJWTError:
        return None

def get_current_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Privilèges administrateur requis pour cette action."
        )
    return current_user

def user_to_dict(user: User) -> dict:
    return {
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name,
        "role": user.role,
        "investor_status": user.investor_status,
        "organization": user.organization,
        "bio": user.bio,
        "is_mre": user.is_mre
    }

@router.post("/register", response_model=TokenResponse)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    import uuid
    from app.models.project import Project
    from app.models.version import ProjectVersion
    from app.models.authorization import InvestorAuthorization

    existing = db.query(User).filter(User.email == request.email.strip().lower()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Une adresse compte existe déjà avec cette adresse email."
        )

    user_role = "investisseur" if request.role == "investisseur" else "porteur"
    new_user_id = f"usr-{user_role[:3]}-{str(uuid.uuid4())[:8]}"

    # Statut KYC : validation automatique pour fluidifier l'expérience d'inscription
    user = User(
        id=new_user_id,
        email=request.email.strip().lower(),
        full_name=request.full_name.strip(),
        role=user_role,
        investor_status="validated" if user_role == "investisseur" else "none",
        organization=request.organization or (f"Diaspora MRE ({request.country_residence})" if request.is_mre else "Investisseur Indépendant"),
        bio=request.bio or f"Profil {user_role} inscrit sur InvestMap.",
        is_mre=bool(request.is_mre)
    )
    db.add(user)
    db.flush()

    # Si investisseur, octroyer l'accès aux opportunités labellisées (ex : SmartDrop)
    if user_role == "investisseur":
        db.add(InvestorAuthorization(
            id=str(uuid.uuid4()),
            investor_id=user.id,
            project_id="proj-smartdrop-fes-001",
            status="granted",
            notes="Accréditation automatique à l'inscription"
        ))

    # Si porteur et qu'un titre de projet est fourni, créer le premier brouillon
    if user_role == "porteur" and request.project_title:
        p_id = str(uuid.uuid4())
        v_id = str(uuid.uuid4())
        new_project = Project(
            id=p_id,
            title=request.project_title.strip(),
            slug=f"{request.project_title.lower().replace(' ', '-')}-{p_id[:6]}",
            sector=request.project_sector or "AgriTech",
            region=request.project_region or "Fès-Meknès",
            city="Maroc",
            stage="Prototype / MVP",
            target_amount_dh=500000.0,
            status="draft",
            owner_id=user.id,
            current_version_id=v_id,
            image_url="/images/projects/smartdrop.jpg"
        )
        db.add(new_project)
        db.add(ProjectVersion(
            id=v_id,
            project_id=p_id,
            version_number=1,
            summary=f"Projet {request.project_title} en cours de constitution.",
            status="draft"
        ))

    db.commit()
    db.refresh(user)

    token = create_access_token(data={"sub": user.id, "role": user.role, "email": user.email})
    return TokenResponse(access_token=token, user=user_to_dict(user))

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email.strip().lower()).first()
    if not user:
        raise HTTPException(
            status_code=404, 
            detail="Identifiants incorrects. Aucun compte n'est associé à cette adresse email."
        )
    
    token = create_access_token(data={"sub": user.id, "role": user.role, "email": user.email})
    return TokenResponse(access_token=token, user=user_to_dict(user))

@router.post("/switch-demo-user", response_model=TokenResponse)
def switch_demo_user(request: SwitchUserRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(status_code=404, detail=f"Compte de démonstration '{request.email}' introuvable.")
    
    token = create_access_token(data={"sub": user.id, "role": user.role, "email": user.email})
    return TokenResponse(access_token=token, user=user_to_dict(user))

@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return user_to_dict(current_user)

@router.get("/demo-profiles")
def get_demo_profiles(db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [user_to_dict(u) for u in users]
