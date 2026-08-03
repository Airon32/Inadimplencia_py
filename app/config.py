import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Dadabase"
    environment: str = "development"
    auth_mode: str = "dev"
    session_secret: str = "change-me-in-production"
    max_upload_mb: int = 20
    
    base_excel_path: str = "data/BASE_INADIMPLENCIA.xlsm"
    default_bi_path: str = "data/RELATORIO_BI.xlsx"
    backup_dir: str = "backups"
    logs_dir: str = "logs"
    
    allowed_networks: list[str] = ["127.0.0.1", "::1", "127.0.0.0/8", "192.168.0.0/16", "10.0.0.0/8"]
    
    # Reconciliation Weights
    weight_nf: int = 40
    weight_pedido: int = 25
    weight_valor: int = 15
    weight_cliente: int = 10
    weight_parcela: int = 5
    weight_vencimento: int = 5
    
    # Reconciliation Thresholds
    threshold_strong: int = 85
    threshold_probable: int = 65

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )

@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if settings.environment.lower() == "production" and settings.session_secret == "change-me-in-production":
        raise RuntimeError("SESSION_SECRET deve ser configurado com um valor seguro em produção.")
    return settings
