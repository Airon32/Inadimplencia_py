import re
from typing import Dict, Any, Optional
from app.services.excel_service import read_base_data, read_bi_data
from app.services.reconciliation_service import run_reconciliation

OPS = ["nexa", "telecom corp", "vertex", "omega", "delta"]

def money(value: float) -> str:
    text = f"{float(value):,.2f}"
    return "R$ " + text.replace(",", "X").replace(".", ",").replace("X", ".")

def tool_consultar_nota(nf: str) -> Dict[str, Any]:
    records, _ = read_base_data(); clean = re.sub(r"\D", "", str(nf)).lstrip("0")
    matches = [r for r in records if re.sub(r"\D", "", str(r.get("NF", ""))).lstrip("0") == clean]
    return {"status": "success" if matches else "not_found", "dados": matches,
            "mensagem": f"Localizei {len(matches)} registro(s) para a NF {nf}." if matches else f"Não encontrei a NF {nf} na base."}

def tool_consultar_cliente(cliente: str) -> Dict[str, Any]:
    records, _ = read_base_data(); term = cliente.upper().strip()
    matches = [r for r in records if term in str(r.get("CLIENTE", "")).upper()]
    total = sum(float(r.get("SALDO_ABERTO") or r.get("VALOR_ORIGINAL") or 0) for r in matches)
    return {"status":"success", "dados":matches, "total_debito":total, "mensagem":f"{len(matches)} título(s) encontrados."}

def tool_calcular_aging(operadora: Optional[str] = None) -> Dict[str, Any]:
    buckets = {k:{"count":0,"total":0.0} for k in ["0-30 dias","31-60 dias","61-90 dias","91-120 dias",">120 dias"]}
    records, _ = read_base_data(); total = 0.0; count = 0
    for r in records:
        if operadora and operadora.upper() not in str(r.get("OPERADORA","")).upper(): continue
        value = float(r.get("SALDO_ABERTO") or r.get("VALOR_ORIGINAL") or 0); aging = str(r.get("AGING", ""))
        bucket = next((key for key in buckets if key.lower() in aging.lower()), ">120 dias")
        buckets[bucket]["count"] += 1; buckets[bucket]["total"] += value; total += value; count += 1
    return {"status":"success", "operadora_filtro":operadora or "Todas", "total_titulos":count, "saldo_total":total, "detalhamento_aging":buckets}

def tool_listar_divergencias() -> Dict[str, Any]:
    base,_ = read_base_data(); result = run_reconciliation(base, read_bi_data())
    items = [x for x in result["items"] if x["status_sugerido"] in {"DIVERGENTE","REVISAR","SEM BI"}]
    return {"status":"success", "dados":items, "total_divergencias":len(items)}

def tool_gerar_resumo_executivo() -> Dict[str, Any]:
    base,_ = read_base_data(); result = run_reconciliation(base, read_bi_data()); aging = tool_calcular_aging()
    risk = aging["detalhamento_aging"]["91-120 dias"]["total"] + aging["detalhamento_aging"][">120 dias"]["total"]
    return {"status":"success", "resumo":{"total":aging["saldo_total"],"titulos":len(base),"taxa":result["summary"]["taxa_conciliacao"],"divergencias":result["summary"]["divergente"],"sem_bi":result["summary"]["sem_bi"],"alto_risco":risk}}

def tool_preparar_alteracao(nf: str, novo_status: str) -> Dict[str, Any]:
    allowed = {"EM ABERTO","EM NEGOCIAÇÃO","PROMESSA DE PAGAMENTO","PAGO","CONTESTADO"}
    status = novo_status.upper().strip()
    if status not in allowed: return {"status":"rejected","mensagem":"Status não permitido para preparação."}
    return {"status":"prepared","acao_solicitada":"MANUAL_STATUS_UPDATE","nf":nf,"novo_status":status,"mensagem":f"Solicitação preparada para a NF {nf}. Um aprovador ainda precisa confirmar."}

def process_agent_query(user_prompt: str) -> Dict[str, Any]:
    prompt = re.sub(r"\s+", " ", user_prompt.strip().lower())[:1000]
    nf = re.search(r"(?:nf|nota(?: fiscal)?)\s*[#:]?\s*(\d{3,12})", prompt)
    if nf:
        data = tool_consultar_nota(nf.group(1))
        if not data["dados"]: return {"text":data["mensagem"],"tool_used":"consultar_nota","raw_data":data}
        item=data["dados"][0]
        return {"text":f"NF {nf.group(1)} encontrada\nCliente: {item.get('CLIENTE','-')}\nOperadora: {item.get('OPERADORA','-')}\nSaldo: {money(item.get('SALDO_ABERTO') or item.get('VALOR_ORIGINAL') or 0)}\nVencimento: {item.get('VENCIMENTO','-')}\nStatus: {item.get('STATUS_PAGAMENTO','EM ABERTO')}","tool_used":"consultar_nota","raw_data":data}
    if any(word in prompt for word in ["diverg", "exceção", "excecoes", "diferença"]):
        data=tool_listar_divergencias(); top=sorted(data["dados"],key=lambda x:x.get("valor_base",0),reverse=True)[:3]
        lines=[f"{x.get('nf')}: {money(x.get('valor_base',0))} - {x.get('status_sugerido')}" for x in top]
        return {"text":f"Encontrei {data['total_divergencias']} exceções que exigem atenção.\n"+"\n".join(lines),"tool_used":"listar_divergencias","raw_data":data}
    if any(word in prompt for word in ["aging","atraso","vencid","90 dias"]):
        op=next((x.upper() for x in OPS if x in prompt),None); data=tool_calcular_aging(op)
        risk=data["detalhamento_aging"]["91-120 dias"]["total"]+data["detalhamento_aging"][">120 dias"]["total"]
        return {"text":f"Aging - {data['operadora_filtro']}\nSaldo total: {money(data['saldo_total'])}\nTítulos: {data['total_titulos']}\nAcima de 90 dias: {money(risk)}\nRecomendação: priorize os maiores saldos críticos e registre o próximo contato.","tool_used":"calcular_aging","raw_data":data}
    client = re.search(r"(?:cliente|empresa|devedor)\s+([\wÀ-ÿ .&-]{2,50})", user_prompt, re.I)
    if client:
        name=client.group(1).strip().rstrip("?.!"); data=tool_consultar_cliente(name)
        return {"text":f"Cliente: {name}\n{data['mensagem']}\nSaldo total: {money(data['total_debito'])}","tool_used":"consultar_cliente","raw_data":data}
    data=tool_gerar_resumo_executivo()["resumo"]
    return {"text":f"Resumo executivo\nCarteira: {money(data['total'])} em {data['titulos']} títulos\nConciliação: {data['taxa']}%\nDivergências: {data['divergencias']}\nSem BI: {data['sem_bi']}\nAlto risco: {money(data['alto_risco'])}\nPróxima ação: revise a fila crítica e as divergências de maior valor.","tool_used":"gerar_resumo_executivo","raw_data":data}
