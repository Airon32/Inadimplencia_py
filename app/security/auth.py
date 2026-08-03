from typing import Optional, List
from fastapi import Request, HTTPException, status, Depends
from pydantic import BaseModel
from itsdangerous import URLSafeTimedSerializer
from app.config import get_settings

ALL_ROLES = [
    "INAD_READ",
    "INAD_ANALYST",
    "INAD_OPERATOR",
    "INAD_APPROVER",
    "INAD_AUDITOR",
    "INAD_ADMIN"
]

# Perfis superiores herdam apenas as capacidades necessárias ao seu trabalho.
ROLE_PERMISSIONS = {
    "INAD_READ": {"INAD_READ"},
    "INAD_ANALYST": {"INAD_READ", "INAD_ANALYST"},
    "INAD_OPERATOR": {"INAD_READ", "INAD_OPERATOR"},
    "INAD_APPROVER": {"INAD_READ", "INAD_ANALYST", "INAD_OPERATOR", "INAD_APPROVER"},
    "INAD_AUDITOR": {"INAD_READ", "INAD_AUDITOR"},
    "INAD_ADMIN": set(ALL_ROLES),
}

class UserSession(BaseModel):
    user_id: str
    name: str
    email: str
    role: str
    department: str = "Financeiro / Inadimplência"

def get_serializer() -> URLSafeTimedSerializer:
    settings = get_settings()
    return URLSafeTimedSerializer(settings.session_secret, salt="inadimplencia-auth")

def create_session_token(user: UserSession) -> str:
    serializer = get_serializer()
    return serializer.dumps(user.model_dump())

def decode_session_token(token: str) -> Optional[UserSession]:
    serializer = get_serializer()
    try:
        data = serializer.loads(token, max_age=86400 * 7) # 7 days
        return UserSession(**data)
    except Exception:
        return None

def get_current_user(request: Request) -> UserSession:
    settings = get_settings()
    token = request.cookies.get("inad_session")
    
    if not token:
        token = request.headers.get("X-Session-Token")
        
    if token:
        user = decode_session_token(token)
        if user:
            return user
            
    # In dev mode, fallback to default admin/approver session if none provided
    if settings.auth_mode == "dev":
        active_role = request.cookies.get("dev_role", "INAD_APPROVER")
        if active_role not in ALL_ROLES:
            active_role = "INAD_APPROVER"
        return UserSession(
            user_id="usr_dev_01",
            name="Airon Cavalcante (Dev)",
            email="airon.cavalcante@empresa.com",
            role=active_role,
            department="Gestão de Inadimplência"
        )
        
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Sessão não encontrada ou expirada. Faça login novamente."
    )

def require_roles(*allowed_roles: str):
    def role_checker(user: UserSession = Depends(get_current_user)) -> UserSession:
        permissions = ROLE_PERMISSIONS.get(user.role, set())
        if not permissions.intersection(allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permissão negada. Perfil exigido: {', '.join(allowed_roles)}. Perfil atual: {user.role}"
            )
        return user
    return role_checker
