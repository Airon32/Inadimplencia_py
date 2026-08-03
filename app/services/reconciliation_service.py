import re
import unicodedata
from typing import List, Dict, Any, Tuple, Optional
# pyrefly: ignore [missing-import]
from rapidfuzz import fuzz
from app.config import get_settings

OPERATOR_MAP = {
    "NEXA": "NEXA TELECOM",
    "NEXA TELECOM": "NEXA TELECOM",
    "TELECOM CORP": "TELECOM CORP",
    "TELECOM CORP S.A.": "TELECOM CORP",
    "VERTEX": "VERTEX TELECOM",
    "VERTEX TELECOM": "VERTEX TELECOM",
    "OMEGA": "OMEGA TELECOM",
    "OMEGA TELECOM": "OMEGA TELECOM",
    "OMEGA TELECOM S.A.": "OMEGA TELECOM",
    "DELTA": "DELTA ENERGIA",
    "DELTA ENERGIA": "DELTA ENERGIA",
    "PHOENIX": "PHOENIX TELECOM",
    "PHOENIX TELECOM": "PHOENIX TELECOM",
    "SIGMA": "SIGMA TELECOM",
    "SIGMA TELECOM": "SIGMA TELECOM"
}

def remove_accents(text: str) -> str:
    if not text:
        return ""
    nfkd = unicodedata.normalize('NFKD', text)
    return "".join([c for c in nfkd if not unicodedata.combining(c)])

def normalize_text(val: Any) -> str:
    if val is None:
        return ""
    text = str(val).strip().upper()
    return remove_accents(text)

def normalize_document(val: Any) -> str:
    if not val:
        return ""
    text = str(val)
    digits = re.sub(r"\D", "", text)
    if not digits:
        return ""
    stripped = digits.lstrip("0")
    return stripped if stripped else "0"

def normalize_operator(val: Any) -> str:
    raw = normalize_text(val)
    for key, normalized in OPERATOR_MAP.items():
        if key in raw:
            return normalized
    return raw.split()[0] if raw else ""

def normalize_client(val: Any) -> str:
    raw = normalize_text(val)
    raw = re.sub(r"\b(S\.?A\.?|LTDA\.?|ME|EPP|EIRELI)\b|\.", "", raw)
    return re.sub(r"\s+", " ", raw).strip()

def normalize_value(val: Any) -> float:
    if val is None or val == "":
        return 0.0
    if isinstance(val, (int, float)):
        return float(val)
    text = str(val).strip().replace("R$", "").replace(" ", "")
    # Check for Brazilian currency format (1.234,56 -> 1234.56)
    if "," in text and "." in text:
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        text = text.replace(",", ".")
    try:
        return float(text)
    except ValueError:
        return 0.0

def normalize_parcela(val: Any) -> str:
    if not val:
        return "1/1"
    text = str(val).strip()
    match = re.search(r"(\d+)\s*(?:DE|/)\s*(\d+)", text, re.IGNORECASE)
    if match:
        p1 = match.group(1).lstrip("0") or "0"
        p2 = match.group(2).lstrip("0") or "0"
        return f"{p1}/{p2}"
    match_single = re.search(r"\d+", text)
    if match_single:
        p1 = match_single.group(0).lstrip("0") or "0"
        return f"{p1}/1"
    return text

def calculate_match_score(base_row: Dict[str, Any], bi_row: Dict[str, Any]) -> Tuple[int, List[str], str]:
    """
    Calculates match score between a BASE record and a BI record.
    Returns: (score, evidence_list, match_type)
    """
    settings = get_settings()
    
    b_nf = normalize_document(base_row.get("NF"))
    bi_nf = normalize_document(bi_row.get("NF"))
    
    b_ped = normalize_text(base_row.get("PEDIDO"))
    bi_ped = normalize_text(bi_row.get("PEDIDO"))
    
    b_val = normalize_value(base_row.get("VALOR_ORIGINAL") or base_row.get("SALDO_ABERTO"))
    bi_val = normalize_value(bi_row.get("VALOR_ABERTO") or bi_row.get("VALOR"))
    
    b_cli = normalize_client(base_row.get("CLIENTE"))
    bi_cli = normalize_client(bi_row.get("CLIENTE"))
    
    b_parc = normalize_parcela(base_row.get("PARCELA"))
    bi_parc = normalize_parcela(bi_row.get("PARCELA"))
    
    b_op = normalize_operator(base_row.get("OPERADORA"))
    bi_op = normalize_operator(bi_row.get("OPERADORA"))
    
    score = 0
    evidences = []
    
    # 1. NF check
    nf_matched = False
    if b_nf and bi_nf and b_nf == bi_nf:
        score += settings.weight_nf
        evidences.append("Mesmo número de NF")
        nf_matched = True
        
    # 2. Pedido check
    ped_matched = False
    if b_ped and bi_ped and b_ped == bi_ped:
        score += settings.weight_pedido
        evidences.append("Mesmo número de Pedido")
        ped_matched = True
        
    # 3. Valor check
    val_diff = abs(b_val - bi_val)
    val_matched = False
    if val_diff <= 0.05:
        score += settings.weight_valor
        evidences.append(f"Valor idêntico (R$ {b_val:,.2f})")
        val_matched = True
    elif nf_matched or ped_matched:
        evidences.append(f"Valor divergente (BASE: R$ {b_val:,.2f} vs BI: R$ {bi_val:,.2f})")
        
    # 4. Cliente check
    if b_cli and bi_cli:
        cli_ratio = fuzz.token_sort_ratio(b_cli, bi_cli)
        if cli_ratio >= 85:
            score += settings.weight_cliente
            evidences.append(f"Cliente coincidente ({b_cli})")
            
    # 5. Parcela check
    if b_parc and bi_parc and b_parc == bi_parc:
        score += settings.weight_parcela
        evidences.append(f"Mesma parcela ({b_parc})")
        
    # 6. Operadora check
    if b_op and bi_op and b_op == bi_op:
        score += settings.weight_vencimento
        evidences.append(f"Operadora coincidente ({b_op})")
        
    match_type = "FUZZY"
    if nf_matched and ped_matched and val_matched:
        match_type = "EXACT_STRONG"
    elif nf_matched and val_matched:
        match_type = "EXACT_NF_VAL"
        
    return min(score, 100), evidences, match_type

def run_reconciliation(
    base_records: List[Dict[str, Any]],
    bi_records: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Executes full multi-pass deterministic & probabilistic reconciliation.
    Enforces single consumption of BI lines.
    Categorizes results into EM ABERTO, DIVERGENTE, SEM BI, REVISAR, etc.
    """
    consumed_bi_indices = set()
    reconciled_items = []
    
    # Track statistics
    count_em_aberto = 0
    count_divergente = 0
    count_sem_bi = 0
    count_revisar = 0
    total_val_base = 0.0
    total_val_bi = 0.0
    
    for base in base_records:
        row_id = base.get("_row_num")
        val_base = normalize_value(base.get("VALOR_ORIGINAL") or base.get("SALDO_ABERTO"))
        total_val_base += val_base
        
        b_nf = normalize_document(base.get("NF"))
        b_ped = normalize_text(base.get("PEDIDO"))
        b_parc = normalize_parcela(base.get("PARCELA"))
        b_op = normalize_operator(base.get("OPERADORA"))
        
        normalized_key = f"{b_op}|{b_nf}|{b_parc}"
        
        best_bi_idx = None
        best_score = 0
        best_evidences = []
        best_match_type = "NONE"
        best_bi_row = None
        
        # Search candidate in BI
        for bi_idx, bi in enumerate(bi_records):
            if bi_idx in consumed_bi_indices:
                continue
                
            score, evidences, m_type = calculate_match_score(base, bi)
            if score > best_score:
                best_score = score
                best_bi_idx = bi_idx
                best_evidences = evidences
                best_match_type = m_type
                best_bi_row = bi
                
        # Determine status
        status_sugerido = "EM ABERTO"
        motivo = ""
        
        if best_bi_idx is not None and best_score >= 65:
            bi_val = normalize_value(best_bi_row.get("VALOR_ABERTO") or best_bi_row.get("VALOR"))
            val_diff = abs(val_base - bi_val)
            
            if val_diff > 0.05 and (b_nf or b_ped):
                status_sugerido = "DIVERGENTE"
                motivo = f"Divergência de valor: BASE R$ {val_base:,.2f} vs BI R$ {bi_val:,.2f}"
                count_divergente += 1
            elif best_score >= 85:
                status_sugerido = "EM ABERTO"
                motivo = " | ".join(best_evidences)
                count_em_aberto += 1
            else:
                status_sugerido = "EM ABERTO (PROVÁVEL)"
                motivo = " | ".join(best_evidences)
                count_em_aberto += 1
                
            consumed_bi_indices.add(best_bi_idx)
            total_val_bi += bi_val
        elif best_bi_idx is not None and best_score > 0:
            status_sugerido = "REVISAR"
            motivo = f"Baixa confiança ({best_score}%): " + " | ".join(best_evidences)
            count_revisar += 1
        else:
            status_sugerido = "SEM BI"
            motivo = "Registro não encontrado no relatório do BI. Exige verificação humana."
            best_score = 0
            count_sem_bi += 1
            
        reconciled_items.append({
            "_row_num": row_id,
            "id_registro": base.get("ID_REGISTRO", f"REG-{row_id}"),
            "operadora": base.get("OPERADORA"),
            "cliente": base.get("CLIENTE"),
            "nf": base.get("NF"),
            "pedido": base.get("PEDIDO"),
            "parcela": base.get("PARCELA"),
            "valor_base": val_base,
            "valor_bi": normalize_value(best_bi_row.get("VALOR_ABERTO")) if best_bi_row else 0.0,
            "status_atual": base.get("STATUS_PAGAMENTO", "EM ABERTO"),
            "status_sugerido": status_sugerido,
            "pontuacao": best_score,
            "motivo": motivo,
            "evidencias": best_evidences,
            "chave_normalizada": normalized_key,
            "bi_matched_row": best_bi_row.get("_bi_row_num") if best_bi_row else None
        })
        
    bi_unmatched_count = len(bi_records) - len(consumed_bi_indices)
    
    return {
        "summary": {
            "total_base_analisado": len(base_records),
            "total_bi_analisado": len(bi_records),
            "bi_consumido": len(consumed_bi_indices),
            "bi_nao_consumido": bi_unmatched_count,
            "em_aberto": count_em_aberto,
            "divergente": count_divergente,
            "sem_bi": count_sem_bi,
            "revisar": count_revisar,
            "valor_total_base": total_val_base,
            "valor_total_bi": total_val_bi,
            "taxa_conciliacao": round((count_em_aberto / len(base_records) * 100), 1) if base_records else 0.0
        },
        "items": reconciled_items
    }
