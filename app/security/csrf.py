import secrets
from fastapi import Request, HTTPException, status
from app.config import get_settings

def generate_csrf_token() -> str:
    return secrets.token_hex(32)

async def verify_csrf_token(request: Request):
    if request.method in ["GET", "HEAD", "OPTIONS"]:
        return
        
    settings = get_settings()
    if settings.auth_mode == "dev":
        return # Flexible in dev testing
        
    csrf_token_cookie = request.cookies.get("csrf_token")
    csrf_token_header = request.headers.get("X-CSRF-Token")
    
    if not csrf_token_cookie or not csrf_token_header or csrf_token_cookie != csrf_token_header:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Validação CSRF falhou. Requisição rejeitada por segurança."
        )
