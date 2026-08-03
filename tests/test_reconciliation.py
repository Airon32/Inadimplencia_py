import pytest
from app.services.reconciliation_service import (
    normalize_document,
    normalize_operator,
    normalize_value,
    normalize_parcela,
    calculate_match_score,
    run_reconciliation
)

def test_normalizers():
    assert normalize_document("NF-000558891") == "558891"
    assert normalize_document("000123") == "123"
    assert normalize_operator("TELECOM CORP S.A.") == "TELECOM CORP"
    assert normalize_operator("OMEGA TELECOM S.A.") == "OMEGA TELECOM"
    assert normalize_value("R$ 1.234,56") == 1234.56
    assert normalize_value(4500.0) == 4500.0
    assert normalize_parcela("Parcela 02 de 03") == "2/3"
    assert normalize_parcela("1/1") == "1/1"

def test_reconciliation_exact_and_divergent():
    base = [
        {"_row_num": 2, "ID_REGISTRO": "REG-1", "OPERADORA": "NEXA TELECOM", "CLIENTE": "ACME", "NF": "558891", "PEDIDO": "PED-1", "PARCELA": "1/3", "VALOR_ORIGINAL": 1000.0, "STATUS_PAGAMENTO": "EM ABERTO"},
        {"_row_num": 3, "ID_REGISTRO": "REG-2", "OPERADORA": "VERTEX TELECOM", "CLIENTE": "GLOBEX", "NF": "558892", "PEDIDO": "PED-2", "PARCELA": "1/1", "VALOR_ORIGINAL": 2000.0, "STATUS_PAGAMENTO": "EM ABERTO"}
    ]
    bi = [
        {"_bi_row_num": 2, "OPERADORA": "NEXA TELECOM", "CLIENTE": "ACME", "NF": "558891", "PEDIDO": "PED-1", "PARCELA": "1/3", "VALOR_ABERTO": 1000.0},
        {"_bi_row_num": 3, "OPERADORA": "VERTEX TELECOM", "CLIENTE": "GLOBEX", "NF": "558892", "PEDIDO": "PED-2", "PARCELA": "1/1", "VALOR_ABERTO": 1500.0} # Divergent value
    ]
    
    res = run_reconciliation(base, bi)
    assert res["summary"]["em_aberto"] == 1
    assert res["summary"]["divergente"] == 1
    assert res["items"][0]["status_sugerido"] == "EM ABERTO"
    assert res["items"][1]["status_sugerido"] == "DIVERGENTE"
