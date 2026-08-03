from pathlib import Path

from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates

from app.security.auth import get_current_user, UserSession, ALL_ROLES
from app.config import get_settings

router = APIRouter(tags=["Páginas Web"])
templates = Jinja2Templates(directory="app/templates")
STATIC_ASSETS = (
    Path("app/static/css/style.css"),
    Path("app/static/js/main.js"),
)

def get_asset_version() -> str:
    """Change the asset URL whenever a frontend file changes."""
    try:
        return str(max(asset.stat().st_mtime_ns for asset in STATIC_ASSETS))
    except OSError:
        return "development"

def get_context(request: Request, user: UserSession, page_name: str) -> dict:
    settings = get_settings()
    return {
        "request": request,
        "user": user,
        "active_page": page_name,
        "available_roles": ALL_ROLES,
        "app_name": settings.app_name,
        "environment": settings.environment,
        "asset_version": get_asset_version(),
    }

@router.get("/")
def page_dashboard(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="dashboard.html", context=get_context(request, user, "dashboard"))

@router.get("/conciliacao")
def page_conciliacao(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="conciliacao.html", context=get_context(request, user, "conciliacao"))

@router.get("/pagamentos")
def page_pagamentos(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="pagamentos.html", context=get_context(request, user, "pagamentos"))

@router.get("/operadoras")
def page_operadoras(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="operadoras.html", context=get_context(request, user, "operadoras"))

@router.get("/agente")
def page_agente(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="agente.html", context=get_context(request, user, "agente"))

@router.get("/auditoria")
def page_auditoria(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="auditoria.html", context=get_context(request, user, "auditoria"))

@router.get("/configuracoes")
def page_configuracoes(request: Request, user: UserSession = Depends(get_current_user)):
    return templates.TemplateResponse(request=request, name="configuracoes.html", context=get_context(request, user, "configuracoes"))
