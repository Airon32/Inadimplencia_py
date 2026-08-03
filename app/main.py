from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.config import get_settings
from app.security.network import NetworkRestrictionMiddleware
from app.services.seed_service import ensure_seed_data
from app.services.audit_service import init_audit_db
from app.routes import pages, authentication, api

settings = get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup tasks
    ensure_seed_data()
    init_audit_db()
    yield

app = FastAPI(
    title=settings.app_name,
    lifespan=lifespan
)

# Network Security Middleware
app.add_middleware(NetworkRestrictionMiddleware)

# Static Files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Register Routers
app.include_router(pages.router)
app.include_router(authentication.router)
app.include_router(api.router)

@app.get("/health", tags=["Infraestrutura"])
def health_check():
    return {
        "status": "healthy",
        "app": settings.app_name,
        "environment": settings.environment,
        "auth_mode": settings.auth_mode
    }