import os
import math
import re
from datetime import date, datetime
from pathlib import Path
import uuid
from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from pydantic import BaseModel

from app.security.auth import require_roles, UserSession
from app.security.csrf import verify_csrf_token
from app.services.excel_service import read_base_data, read_bi_data, write_reconciliation_batch
from app.services.reconciliation_service import normalize_operator, run_reconciliation
from app.services.audit_service import log_audit_event, get_audit_logs
from app.services.agent_service import process_agent_query, tool_preparar_alteracao, tool_calcular_aging
from app.config import get_settings

router = APIRouter(prefix="/api", tags=["API Principal"])

# In-memory storage for active simulation batches before human approval
SIMULATION_CACHE: Dict[str, Dict[str, Any]] = {}

class AgentQueryRequest(BaseModel):
    prompt: str

class AgentActionRequest(BaseModel):
    nf: str
    novo_status: str

class ApplyBatchRequest(BaseModel):
    lote_id: str


AGING_BUCKETS = ("0-30", "31-60", "61-90", "91-120", ">120")


def _safe_float(value: Any) -> float:
    """Convert Excel/currency values to a finite JSON-safe float."""
    if value is None or value == "" or isinstance(value, bool):
        return 0.0
    if isinstance(value, (int, float)):
        number = float(value)
        return number if math.isfinite(number) else 0.0

    text = re.sub(r"[^0-9,.\-]", "", str(value).strip())
    if not text or text == "-":
        return 0.0
    if "," in text and "." in text:
        if text.rfind(",") > text.rfind("."):
            text = text.replace(".", "").replace(",", ".")
        else:
            text = text.replace(",", "")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        number = float(text)
        return number if math.isfinite(number) else 0.0
    except (TypeError, ValueError):
        return 0.0


def _clean_text(value: Any, default: str = "") -> str:
    if value is None:
        return default
    text = str(value).strip()
    return text if text else default


def _json_date(value: Any) -> Optional[str]:
    """Return dates in ISO format and never expose an Excel/Python date object."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = _clean_text(value)
    iso_match = re.match(r"^(\d{4}-\d{2}-\d{2})", text)
    return iso_match.group(1) if iso_match else text


def _aging_bucket(record: Dict[str, Any]) -> str:
    aging = _clean_text(record.get("AGING")).upper().replace("DIAS", "").strip()
    compact = re.sub(r"\s+", "", aging)
    if ">120" in compact or "ACIMADE120" in compact:
        return ">120"
    for bucket in ("91-120", "61-90", "31-60", "0-30"):
        if bucket in compact:
            return bucket

    raw_days = record.get("DIAS_ATRASO")
    if raw_days not in (None, ""):
        days = max(0, int(_safe_float(raw_days)))
    else:
        due = record.get("VENCIMENTO")
        if isinstance(due, datetime):
            due = due.date()
        if isinstance(due, date):
            days = max(0, (date.today() - due).days)
        else:
            days = 0

    if days <= 30:
        return "0-30"
    if days <= 60:
        return "31-60"
    if days <= 90:
        return "61-90"
    if days <= 120:
        return "91-120"
    return ">120"


def _risk_level(critical_percentage: float) -> str:
    if critical_percentage >= 50:
        return "CRÍTICO"
    if critical_percentage >= 30:
        return "ALTO"
    if critical_percentage >= 15:
        return "MÉDIO"
    return "BAIXO"


def _portfolio_item(record: Dict[str, Any]) -> Dict[str, Any]:
    value = _safe_float(record.get("SALDO_ABERTO") or record.get("VALOR_ORIGINAL"))
    aging = str(record.get("AGING") or "")
    days = 0
    if ">120" in aging: days = 150
    elif "91-120" in aging: days = 105
    elif "61-90" in aging: days = 75
    elif "31-60" in aging: days = 45
    elif "0-30" in aging: days = 15
    risk_points = min(60, round(days / 2.5)) + min(40, round(value / 1000))
    priority = "CRÍTICA" if risk_points >= 70 else "ALTA" if risk_points >= 45 else "MÉDIA" if risk_points >= 25 else "BAIXA"
    action = "Escalar cobrança e validar disputa" if priority == "CRÍTICA" else "Contatar cliente hoje" if priority == "ALTA" else "Programar lembrete" if priority == "MÉDIA" else "Monitorar"
    return {
        "id_registro": record.get("ID_REGISTRO"), "operadora": record.get("OPERADORA"),
        "cliente": record.get("CLIENTE"), "cnpj": record.get("CNPJ"), "nf": record.get("NF"),
        "pedido": record.get("PEDIDO"), "parcela": record.get("PARCELA"), "saldo_aberto": value,
        "vencimento": _json_date(record.get("VENCIMENTO")), "aging": aging, "status": record.get("STATUS_PAGAMENTO", "EM ABERTO"),
        "prioridade": priority, "score_risco": risk_points, "proxima_acao": action,
    }

@router.get("/portfolio")
def get_portfolio(user: UserSession = Depends(require_roles("INAD_READ"))):
    records, file_hash = read_base_data()
    items = sorted((_portfolio_item(r) for r in records), key=lambda item: (-item["score_risco"], -item["saldo_aberto"]))
    return {"total": len(items), "file_version": file_hash[:12], "items": items}


@router.get("/operators")
def get_operators(user: UserSession = Depends(require_roles("INAD_READ"))):
    records, _ = read_base_data()
    grouped: Dict[str, List[Dict[str, Any]]] = {}
    for record in records:
        name = normalize_operator(record.get("OPERADORA")) or "OUTROS"
        grouped.setdefault(name, []).append(record)

    operators = []
    for name, operator_records in grouped.items():
        aging = {bucket: {"count": 0, "total": 0.0} for bucket in AGING_BUCKETS}
        clients: Dict[str, Dict[str, Any]] = {}
        titles = []

        for record in operator_records:
            balance = _safe_float(record.get("SALDO_ABERTO") or record.get("VALOR_ORIGINAL"))
            bucket = _aging_bucket(record)
            aging[bucket]["count"] += 1
            aging[bucket]["total"] += balance

            client_name = _clean_text(record.get("CLIENTE"), "NÃO INFORMADO")
            client = clients.setdefault(client_name, {"cliente": client_name, "qtd": 0, "saldo": 0.0})
            client["qtd"] += 1
            client["saldo"] += balance

            portfolio_item = _portfolio_item({**record, "AGING": bucket})
            titles.append({
                "nf": _clean_text(record.get("NF"), "-"),
                "cliente": client_name,
                "saldo": round(balance, 2),
                "vencimento": _json_date(record.get("VENCIMENTO")),
                "aging": bucket,
                "status": _clean_text(record.get("STATUS_PAGAMENTO"), "EM ABERTO"),
                "prioridade": portfolio_item["prioridade"],
                "score_risco": portfolio_item["score_risco"],
            })

        for bucket_data in aging.values():
            bucket_data["total"] = round(bucket_data["total"], 2)

        total_balance = round(sum(item["total"] for item in aging.values()), 2)
        high_risk_balance = round(aging["91-120"]["total"] + aging[">120"]["total"], 2)
        critical_percentage = round((high_risk_balance / total_balance * 100) if total_balance > 0 else 0.0, 2)
        top_clients = sorted(clients.values(), key=lambda item: (-item["saldo"], item["cliente"]))[:5]
        for client in top_clients:
            client["saldo"] = round(client["saldo"], 2)
        titles.sort(key=lambda item: (-item["score_risco"], -item["saldo"], item["nf"]))

        operators.append({
            "nome": name,
            "qtd_titulos": len(operator_records),
            "saldo_total": total_balance,
            "saldo_alto_risco": high_risk_balance,
            "percentual_critico": critical_percentage,
            "nivel_risco": _risk_level(critical_percentage),
            "aging": aging,
            "top_clientes": top_clients,
            "titulos": titles,
        })

    operators.sort(key=lambda item: (-item["saldo_total"], item["nome"]))
    return {
        "total_operadoras": len(operators),
        "saldo_total": round(sum(item["saldo_total"] for item in operators), 2),
        "operadoras": operators,
    }

@router.get("/dashboard")
def get_dashboard(user: UserSession = Depends(require_roles("INAD_READ"))):
    base_records, _ = read_base_data()
    bi_records = read_bi_data()
    rec_result = run_reconciliation(base_records, bi_records)
    aging_data = tool_calcular_aging()
    
    # Calculate Operadora breakdown
    op_breakdown = {}
    for r in base_records:
        op = str(r.get("OPERADORA", "Outros")).upper()
        val = float(r.get("VALOR_ORIGINAL") or r.get("SALDO_ABERTO") or 0.0)
        if op not in op_breakdown:
            op_breakdown[op] = {"saldo": 0.0, "qtd": 0}
        op_breakdown[op]["saldo"] += val
        op_breakdown[op]["qtd"] += 1

    return {
        "user": user.name,
        "role": user.role,
        "kpis": {
            "total_carteira": aging_data["saldo_total"],
            "titulos_total": aging_data["total_titulos"],
            "taxa_conciliacao": rec_result["summary"]["taxa_conciliacao"],
            "divergencias_count": rec_result["summary"]["divergente"],
            "sem_bi_count": rec_result["summary"]["sem_bi"],
            "alto_risco_acima_90d": aging_data["detalhamento_aging"]["91-120 dias"]["total"] + aging_data["detalhamento_aging"][">120 dias"]["total"]
        },
        "aging": aging_data["detalhamento_aging"],
        "operadoras": op_breakdown,
        "reconciliacao_sumario": rec_result["summary"]
    }

@router.get("/notes/{nf}")
def get_note_by_nf(nf: str, user: UserSession = Depends(require_roles("INAD_READ"))):
    base_records, _ = read_base_data()
    target_nf = str(nf).strip()
    
    found = [r for r in base_records if str(r.get("NF", "")).strip() == target_nf]
    if not found:
        raise HTTPException(status_code=404, detail=f"Nota Fiscal {nf} não encontrada.")
    return {"nota": found[0]}

@router.post("/reconciliation/simulate")
async def simulate_reconciliation(
    file: Optional[UploadFile] = File(None),
    _csrf: None = Depends(verify_csrf_token),
    user: UserSession = Depends(require_roles("INAD_ANALYST", "INAD_OPERATOR"))
):
    settings = get_settings()
    bi_filepath = settings.default_bi_path
    bi_filename = "RELATORIO_BI.xlsx"
    
    if file and file.filename:
        safe_name = Path(file.filename).name
        extension = Path(safe_name).suffix.lower()
        if extension not in {".xlsx", ".xlsm"}:
            raise HTTPException(status_code=415, detail="Formato não permitido. Envie uma planilha .xlsx ou .xlsm.")
        contents = await file.read(settings.max_upload_mb * 1024 * 1024 + 1)
        if len(contents) > settings.max_upload_mb * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"Arquivo maior que o limite de {settings.max_upload_mb} MB.")
        # Save temporary uploaded file
        bi_filename = safe_name
        temp_dir = os.path.join(settings.backup_dir, "temp_bi")
        os.makedirs(temp_dir, exist_ok=True)
        bi_filepath = os.path.join(temp_dir, f"upload_{uuid.uuid4().hex[:8]}_{safe_name}")
        with open(bi_filepath, "wb") as buffer:
            buffer.write(contents)

    base_records, hash_before = read_base_data()
    bi_records = read_bi_data(bi_filepath)
    
    if not base_records:
        raise HTTPException(status_code=400, detail="Base de inadimplência vazia ou não carregada.")
        
    rec_result = run_reconciliation(base_records, bi_records)
    
    # Generate unique Lote ID
    lote_id = f"CONC-{uuid.uuid4().hex[:8].upper()}"
    
    # Cache simulation result for approval step
    SIMULATION_CACHE[lote_id] = {
        "lote_id": lote_id,
        "bi_filename": bi_filename,
        "hash_before": hash_before,
        "items": rec_result["items"],
        "summary": rec_result["summary"],
        "created_by": user.email,
        "created_at": os.path.basename(bi_filepath)
    }
    
    log_audit_event(
        user=user.email,
        role=user.role,
        event="RECONCILIATION_SIMULATED",
        resultado="SUCCESS",
        lote=lote_id,
        arquivo_bi=bi_filename,
        detalhes=f"Simulação criada com {len(rec_result['items'])} registros. {rec_result['summary']['em_aberto']} em aberto, {rec_result['summary']['divergente']} divergentes."
    )

    return {
        "lote_id": lote_id,
        "arquivo_bi": bi_filename,
        "summary": rec_result["summary"],
        "items": rec_result["items"]
    }

@router.post("/reconciliation/apply")
def apply_reconciliation(
    req: ApplyBatchRequest,
    _csrf: None = Depends(verify_csrf_token),
    user: UserSession = Depends(require_roles("INAD_APPROVER"))
):
    lote_id = req.lote_id
    if lote_id not in SIMULATION_CACHE:
        raise HTTPException(status_code=404, detail="Lote de simulação não encontrado ou expirado. Gere uma nova simulação.")
        
    sim_data = SIMULATION_CACHE[lote_id]
    items_to_update = sim_data["items"]
    bi_filename = sim_data["bi_filename"]
    
    # Apply batch write to Excel
    success, backup_path, hash_before, hash_after = write_reconciliation_batch(
        updates=items_to_update,
        user_email=user.email,
        lote_id=lote_id,
        bi_filename=bi_filename
    )
    
    if not success:
        log_audit_event(
            user=user.email,
            role=user.role,
            event="RECONCILIATION_APPLIED",
            resultado="FAILED",
            lote=lote_id,
            arquivo_bi=bi_filename,
            detalhes="Falha na gravação em bloco do lote no Excel."
        )
        raise HTTPException(status_code=500, detail="Erro ao gravar atualizações na planilha Excel.")
        
    # Log successful audit event
    log_audit_event(
        user=user.email,
        role=user.role,
        event="RECONCILIATION_APPLIED",
        resultado="SUCCESS",
        lote=lote_id,
        arquivo_bi=bi_filename,
        hash_anterior=hash_before,
        hash_posterior=hash_after,
        detalhes=f"Lote {lote_id} aprovado e gravado com sucesso. Backup: {os.path.basename(backup_path)}."
    )
    
    # Remove from cache after successful application
    del SIMULATION_CACHE[lote_id]
    
    return {
        "status": "success",
        "mensagem": f"Lote {lote_id} gravado na planilha BASE com sucesso!",
        "lote_id": lote_id,
        "backup_gerado": os.path.basename(backup_path),
        "hash_anterior": hash_before,
        "hash_posterior": hash_after
    }

@router.get("/audit")
def get_audit_history(
    limit: int = 100,
    lote: Optional[str] = None,
    nf: Optional[str] = None,
    user: UserSession = Depends(require_roles("INAD_AUDITOR"))
):
    logs = get_audit_logs(limit=limit, lote=lote, nf=nf)
    return {"total": len(logs), "logs": logs}

@router.post("/agent/query")
def query_ai_agent(
    req: AgentQueryRequest,
    _csrf: None = Depends(verify_csrf_token),
    user: UserSession = Depends(require_roles("INAD_READ"))
):
    if not req.prompt.strip():
        raise HTTPException(status_code=400, detail="Prompt não pode ser vazio.")
        
    res = process_agent_query(req.prompt)
    return res

@router.post("/agent/action")
def prepare_agent_action(
    req: AgentActionRequest,
    _csrf: None = Depends(verify_csrf_token),
    user: UserSession = Depends(require_roles("INAD_OPERATOR"))
):
    res = tool_preparar_alteracao(req.nf, req.novo_status)
    log_audit_event(
        user=user.email,
        role=user.role,
        event="AGENT_ACTION_PREPARED",
        resultado="SUCCESS",
        nf=req.nf,
        status_novo=req.novo_status,
        detalhes=f"Solicitação via IA criada para NF {req.nf} com status {req.novo_status}."
    )
    return res
