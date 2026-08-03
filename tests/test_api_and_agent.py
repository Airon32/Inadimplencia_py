from datetime import date, datetime

from fastapi.testclient import TestClient

from app.main import app
from app.routes import api as api_routes
from app.services.agent_service import tool_preparar_alteracao

client = TestClient(app)

def test_all_pages_render():
    for path in ["/", "/conciliacao", "/pagamentos", "/operadoras", "/agente", "/auditoria", "/configuracoes"]:
        response = client.get(path)
        assert response.status_code == 200, path
        assert "Gestão de inadimplência" in response.text

def test_read_apis_for_approver():
    for path in ["/api/dashboard", "/api/portfolio", "/api/operators"]:
        response = client.get(path)
        assert response.status_code == 200, response.text

def test_agent_queries_return_grounded_tools():
    cases = {"Gere um resumo executivo": "gerar_resumo_executivo", "Qual o aging acima de 90 dias?": "calcular_aging", "Quais são as divergências?": "listar_divergencias", "Quanto o cliente ACME possui em aberto?": "consultar_cliente"}
    for prompt, expected_tool in cases.items():
        response = client.post("/api/agent/query", json={"prompt": prompt})
        assert response.status_code == 200
        assert response.json()["tool_used"] == expected_tool
        assert response.json()["text"]

def test_agent_rejects_empty_prompt():
    assert client.post("/api/agent/query", json={"prompt": "   "}).status_code == 400

def test_action_status_allowlist():
    assert tool_preparar_alteracao("123", "PAGO")["status"] == "prepared"
    assert tool_preparar_alteracao("123", "APAGAR BASE")["status"] == "rejected"

def test_portfolio_is_sorted_by_risk():
    items = client.get("/api/portfolio").json()["items"]
    assert items
    assert [item["score_risco"] for item in items] == sorted([item["score_risco"] for item in items], reverse=True)

def test_operator_can_simulate_but_cannot_apply():
    cookies = {"dev_role": "INAD_OPERATOR"}
    simulation = client.post("/api/reconciliation/simulate", cookies=cookies)
    assert simulation.status_code == 200, simulation.text
    lote_id = simulation.json()["lote_id"]
    application = client.post("/api/reconciliation/apply", json={"lote_id": lote_id}, cookies=cookies)
    assert application.status_code == 403


def test_operators_api_contract_and_sums(monkeypatch):
    records = [
        {
            "OPERADORA": "NEXA TELECOM", "CLIENTE": "ACME", "NF": 1001,
            "SALDO_ABERTO": 100.0, "AGING": "0-30 dias",
            "VENCIMENTO": datetime(2026, 7, 20, 12, 30), "STATUS_PAGAMENTO": "EM ABERTO",
        },
        {
            "OPERADORA": "NEXA TELECOM", "CLIENTE": "ACME", "NF": "1002",
            "SALDO_ABERTO": "R$ 300,00", "AGING": "91-120 dias",
            "VENCIMENTO": date(2026, 4, 1), "STATUS_PAGAMENTO": "CONTESTADO",
        },
        {
            "OPERADORA": "VERTEX TELECOM S.A.", "CLIENTE": "BETA", "NF": "2001",
            "SALDO_ABERTO": 400.0, "DIAS_ATRASO": 130,
            "VENCIMENTO": date(2026, 3, 1), "STATUS_PAGAMENTO": "EM ABERTO",
        },
        {
            "OPERADORA": "VERTEX TELECOM", "CLIENTE": "GAMA", "NF": "2002",
            "VALOR_ORIGINAL": 200.0, "DIAS_ATRASO": 45,
            "VENCIMENTO": None, "STATUS_PAGAMENTO": None,
        },
    ]
    monkeypatch.setattr(api_routes, "read_base_data", lambda: (records, "version-hash"))

    response = client.get("/api/operators")
    assert response.status_code == 200, response.text
    payload = response.json()
    assert set(payload) == {"total_operadoras", "saldo_total", "operadoras"}
    assert payload["total_operadoras"] == 2
    assert payload["saldo_total"] == 1000.0

    operators = {item["nome"]: item for item in payload["operadoras"]}
    nexa = operators["NEXA TELECOM"]
    assert set(nexa) == {
        "nome", "qtd_titulos", "saldo_total", "saldo_alto_risco",
        "percentual_critico", "nivel_risco", "aging", "top_clientes", "titulos",
    }
    assert nexa["qtd_titulos"] == 2
    assert nexa["saldo_total"] == 400.0
    assert nexa["saldo_alto_risco"] == 300.0
    assert nexa["percentual_critico"] == 75.0
    assert nexa["nivel_risco"] == "CRÍTICO"
    assert nexa["aging"]["0-30"] == {"count": 1, "total": 100.0}
    assert nexa["aging"]["91-120"] == {"count": 1, "total": 300.0}
    assert nexa["top_clientes"] == [{"cliente": "ACME", "qtd": 2, "saldo": 400.0}]
    assert nexa["titulos"][0]["nf"] == "1002"
    assert nexa["titulos"][0]["vencimento"] == "2026-04-01"
    assert nexa["titulos"][1]["vencimento"] == "2026-07-20"

    for operator in payload["operadoras"]:
        assert operator["saldo_total"] == sum(bucket["total"] for bucket in operator["aging"].values())
        assert operator["qtd_titulos"] == sum(bucket["count"] for bucket in operator["aging"].values())
        assert operator["saldo_total"] == sum(title["saldo"] for title in operator["titulos"])
    assert payload["saldo_total"] == sum(operator["saldo_total"] for operator in payload["operadoras"])
