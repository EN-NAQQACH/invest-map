from datetime import datetime, timezone, timedelta
from typing import Optional
import jwt
from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel, ValidationError
from sqlalchemy import text
from app.services import supabase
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

def identity_profile(db, auth_id):
    profile_id = db.scalar(text("SELECT id FROM investmap.users WHERE auth_id = CAST(:uid AS uuid)"),
                           {"uid": auth_id})
    return db.get(User, profile_id) if profile_id else None


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session non authentifiée. Veuillez vous connecter."
        )
    token = authorization[7:].strip()
    if settings.INVESTMAP_SUPABASE:
        result = supabase.request("GET", "/auth/v1/user", token=token)
        if not result.is_success:
            raise HTTPException(401, "Session Supabase expirée ou invalide.")
        profile = identity_profile(db, result.json()["id"])
        if not profile:
            raise HTTPException(401, "Profil InvestMap non associé.")
        return profile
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
    try:
        return get_current_user(authorization, db)
    except HTTPException as exc:
        if exc.status_code != 401:
            raise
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

def create_profile(request: RegisterRequest, db: Session, auth_id=None):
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

    # La validation automatique est réservée aux profils de démonstration.
    user = User(
        id=new_user_id,
        email=request.email.strip().lower(),
        full_name=request.full_name.strip(),
        role=user_role,
        investor_status=("pending" if auth_id else "validated") if user_role == "investisseur" else "none",
        organization=request.organization or (f"Diaspora MRE ({request.country_residence})" if request.is_mre else "Investisseur Indépendant"),
        bio=request.bio or f"Profil {user_role} inscrit sur InvestMap.",
        is_mre=bool(request.is_mre)
    )
    db.add(user)
    db.flush()

    if auth_id:
        db.execute(text("UPDATE investmap.users SET auth_id = CAST(:uid AS uuid) WHERE id = :id"),
                   {"uid": auth_id, "id": user.id})
    elif user_role == "investisseur":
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
            image_url=None if auth_id else "/images/projects/smartdrop.jpg"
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

    return user


class ConfirmationRequired(BaseModel):
    confirmation_required: bool = True


def cloud_session(db, data):
    identity = data["user"]
    if not identity.get("email_confirmed_at"):
        raise HTTPException(403, "Confirmez votre adresse e-mail avant de vous connecter.")
    profile = identity_profile(db, identity["id"])
    if not profile:
        # Metadata is user controlled. Only ordinary roles can be provisioned here.
        meta = identity.get("user_metadata") or {}
        fields = {k: meta[k] for k in RegisterRequest.model_fields
                  if k in meta and k not in ("email", "password")}
        fields.setdefault("full_name", identity["email"].split("@")[0])
        fields.setdefault("role", "investisseur")
        try:
            form = RegisterRequest(email=identity["email"], password="", **fields)
        except ValidationError:
            raise HTTPException(400, "Profil invalide.") from None
        profile = create_profile(form, db, identity["id"])
    return TokenResponse(access_token=data["access_token"], user=user_to_dict(profile))


@router.post("/register", response_model=TokenResponse | ConfirmationRequired)
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    if settings.INVESTMAP_SUPABASE:
        if request.role not in ("investisseur", "porteur") or len(request.password) < 6:
            raise HTTPException(400, "Profil ou mot de passe invalide.")
        result = supabase.request("POST", "/auth/v1/signup", json={
            "email": request.email.strip().lower(), "password": request.password,
            "data": request.model_dump(exclude={"email", "password"}, exclude_none=True),
        })
        if not result.is_success:
            raise HTTPException(400, "Inscription impossible. Vérifiez vos informations ou réessayez plus tard.")
        data = result.json()
        if not data.get("access_token"):
            return ConfirmationRequired()
        return cloud_session(db, data)
    user = create_profile(request, db)
    token = create_access_token(data={"sub": user.id, "role": user.role, "email": user.email})
    return TokenResponse(access_token=token, user=user_to_dict(user))

@router.post("/login", response_model=TokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    if settings.INVESTMAP_SUPABASE:
        if not request.password:
            raise HTTPException(401, "Mot de passe requis.")
        result = supabase.request("POST", "/auth/v1/token?grant_type=password", json={
            "email": request.email.strip().lower(), "password": request.password,
        })
        if not result.is_success:
            raise HTTPException(401, "Identifiants incorrects ou adresse e-mail non confirmée.")
        return cloud_session(db, result.json())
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
    if settings.INVESTMAP_SUPABASE:
        raise HTTPException(404, "Mode démonstration désactivé.")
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
    if settings.INVESTMAP_SUPABASE:
        return []
    users = db.query(User).all()
    return [user_to_dict(u) for u in users]
