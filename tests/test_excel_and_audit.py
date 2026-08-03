import os
import pytest
from app.services.seed_service import ensure_seed_data
from app.services.excel_service import read_base_data, read_bi_data
from app.services.audit_service import log_audit_event, get_audit_logs

def test_seed_and_excel_reading():
    ensure_seed_data("data")
    base, hash_val = read_base_data()
    bi = read_bi_data()
    
    assert len(base) > 0
    assert len(bi) > 0
    assert hash_val != ""
    assert "NF" in base[0]

def test_audit_logging():
    log_audit_event(
        user="test.user@empresa.com",
        role="INAD_ANALYST",
        event="TEST_EVENT",
        resultado="SUCCESS",
        detalhes="Teste de unidade de auditoria"
    )
    logs = get_audit_logs(limit=10)
    assert len(logs) > 0
    assert logs[0]["user"] == "test.user@empresa.com"
