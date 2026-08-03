from fastapi import APIRouter, Response, Depends, Form, Request
from starlette.responses import JSONResponse, RedirectResponse
from app.security.auth import UserSession, create_session_token, ALL_ROLES, get_current_user

router = APIRouter(prefix="/auth", tags=["Autenticação"])

@router.post("/switch-role")
def switch_dev_role(request: Request, role: str = Form(...), response: Response = None):
    from app.config import get_settings
    if get_settings().auth_mode != "dev":
        return JSONResponse(status_code=404, content={"detail": "Recurso disponível apenas em desenvolvimento."})
    if role not in ALL_ROLES:
        return JSONResponse(status_code=400, content={"detail": "Perfil inválido."})
        
    redirect = RedirectResponse(url="/", status_code=303)
    redirect.set_cookie(key="dev_role", value=role, httponly=True, samesite="strict", secure=request.url.scheme == "https")
    return redirect

@router.get("/me")
def current_user_info(user: UserSession = Depends(get_current_user)):
    return {
        "user": user.model_dump(),
        "available_roles": ALL_ROLES
    }

@router.post("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie("inad_session")
    response.delete_cookie("dev_role")
    return response
