import pytest
from app.services.reconciliation_service import (
    remove_accents,
    normalize_text,
    normalize_document,
    normalize_operator,
    normalize_client,
    normalize_value,
    normalize_parcela,
)

def test_remove_accents():
    assert remove_accents("TELECOM CORP") == "TELECOM CORP"
    assert remove_accents("AÇÃÓÜê") == "ACAOUe"
    assert remove_accents("") == ""
    assert remove_accents(None) == ""

def test_normalize_text():
    assert normalize_text("  telecom corp  ") == "TELECOM CORP"
    assert normalize_text(None) == ""
    assert normalize_text(123) == "123"

def test_normalize_document():
    assert normalize_document("NF-000558891") == "558891"
    assert normalize_document("000123") == "123"
    assert normalize_document("0000") == "0"
    assert normalize_document("") == ""
    assert normalize_document(None) == ""

def test_normalize_operator():
    assert normalize_operator("TELECOM CORP S.A.") == "TELECOM CORP"
    assert normalize_operator("OMEGA TELECOM S.A.") == "OMEGA TELECOM"
    assert normalize_operator("NEXA TELECOM") == "NEXA TELECOM"
    assert normalize_operator("VERTEX TELECOM") == "VERTEX TELECOM"
    assert normalize_operator("DELTA ENERGIA") == "DELTA ENERGIA"
    assert normalize_operator("PHOENIX TELECOM") == "PHOENIX TELECOM"
    assert normalize_operator("SIGMA TELECOM") == "SIGMA TELECOM"
    assert normalize_operator(None) == ""

def test_normalize_client():
    assert normalize_client("EMPRESA ACME LTDA.") == "EMPRESA ACME"
    assert normalize_client("GLOBAL TECH S.A.") == "GLOBAL TECH"
    assert normalize_client("LOJA ME") == "LOJA"
    assert normalize_client(None) == ""

def test_normalize_value():
    assert normalize_value("R$ 1.234,56") == 1234.56
    assert normalize_value("1.234,56") == 1234.56
    assert normalize_value("1234,56") == 1234.56
    assert normalize_value(4500.0) == 4500.0
    assert normalize_value(100) == 100.0
    assert normalize_value("") == 0.0
    assert normalize_value(None) == 0.0
    assert normalize_value("invalido") == 0.0

def test_normalize_parcela():
    assert normalize_parcela("Parcela 02 de 03") == "2/3"
    assert normalize_parcela("01/05") == "1/5"
    assert normalize_parcela("1/1") == "1/1"
    assert normalize_parcela("2") == "2/1"
    assert normalize_parcela("") == "1/1"
    assert normalize_parcela(None) == "1/1"
