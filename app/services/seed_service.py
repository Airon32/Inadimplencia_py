import os
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment

BASE_HEADERS = [
    "ID_REGISTRO", "OPERADORA", "CLIENTE", "CNPJ", "NF", "PEDIDO", "PARCELA",
    "VALOR_ORIGINAL", "SALDO_ABERTO", "EMISSAO", "VENCIMENTO", "DIAS_ATRASO",
    "AGING", "STATUS_OPERACIONAL", "VENDEDOR", "APTO_PAGAMENTO", "RMA", "OBSERVACAO",
    "STATUS_PAGAMENTO", "CONFIANCA_CONCILIACAO", "MOTIVO_CONCILIACAO",
    "DATA_CONCILIACAO", "USUARIO_CONCILIACAO", "CHAVE_NORMALIZADA",
    "ARQUIVO_BI", "LOTE_CONCILIACAO", "ATUALIZADO_EM"
]

BI_HEADERS = [
    "OPERADORA", "CLIENTE", "CNPJ", "NF", "PEDIDO", "PARCELA", "VALOR_ABERTO", "VENCIMENTO"
]

SAMPLE_BASE_DATA = [
    ["REG-000101", "NEXA TELECOM", "NEXORA TECNOLOGIA LTDA", "12.345.678/0001-90", "558891", "PED-9011", "1/3", 1250.00, 1250.00, "2026-03-15", "2026-04-15", 106, "91-120 dias", "EM COBRANCA", "RAFAEL MONTEIRO", "SIM", "-", "Pendente conciliação", "EM ABERTO", "", "", "", "", "NEXA TELECOM|558891|1/3", "", "", ""],
    ["REG-000102", "TELECOM CORP S.A.", "SOLARIS ENGENHARIA", "98.765.432/0001-10", "558892", "PED-9012", "2/3", 3400.50, 3400.50, "2026-04-10", "2026-05-10", 81, "61-90 dias", "REPADRONIZACAO", "CAMILA FERREIRA", "SIM", "-", "Pendente conciliação", "EM ABERTO", "", "", "", "", "TELECOM CORP|558892|2/3", "", "", ""],
    ["REG-000103", "VERTEX TELECOM", "VERTIS CONSULTORIA SA", "45.123.789/0001-55", "558893", "PED-9013", "1/1", 890.00, 890.00, "2026-01-20", "2026-02-20", 160, ">120 dias", "JURIDICO", "THIAGO REZENDE", "SIM", "-", "Contestação em andamento", "EM ABERTO", "", "", "", "", "VERTEX TELECOM|558893|1/1", "", "", ""],
    ["REG-000104", "DELTA ENERGIA", "KRYPTON INDÚSTRIAS S.A.", "33.444.555/0001-22", "558894", "PED-9014", "1/2", 15000.00, 15000.00, "2026-02-15", "2026-03-15", 137, ">120 dias", "EM COBRANCA", "JULIANA PAES", "SIM", "-", "Valor sob verificação", "EM ABERTO", "", "", "", "", "DELTA ENERGIA|558894|1/2", "", "", ""],
    ["REG-000105", "OMEGA TELECOM S.A.", "ZAFIRA COMÉRCIO LTDA", "66.777.888/0001-33", "558895", "PED-9015", "2/2", 4500.00, 4500.00, "2026-05-01", "2026-06-01", 59, "31-60 dias", "NEGOCIACAO", "RAFAEL MONTEIRO", "SIM", "-", "Acordo comercial", "EM ABERTO", "", "", "", "", "OMEGA TELECOM|558895|2/2", "", "", ""],
    ["REG-000106", "NEXA TELECOM", "ORBITAL LOGÍSTICA S.A.", "11.222.333/0001-44", "558896", "PED-9016", "3/3", 2300.00, 2300.00, "2026-03-01", "2026-04-01", 120, "91-120 dias", "EM COBRANCA", "CAMILA FERREIRA", "SIM", "-", "Notificação enviada", "EM ABERTO", "", "", "", "", "NEXA TELECOM|558896|3/3", "", "", ""],
    ["REG-000107", "VERTEX TELECOM", "FENIX TRANSPORTES ME", "55.666.777/0001-88", "558897", "PED-9017", "1/1", 780.00, 780.00, "2026-04-18", "2026-05-18", 73, "61-90 dias", "REPADRONIZACAO", "THIAGO REZENDE", "SIM", "-", "Em aberto no BI", "EM ABERTO", "", "", "", "", "VERTEX TELECOM|558897|1/1", "", "", ""],
    ["REG-000108", "DELTA ENERGIA", "ATLAS SIDERÚRGICA", "88.999.000/0001-99", "558898", "PED-9018", "1/3", 12500.00, 12500.00, "2026-01-10", "2026-02-10", 170, ">120 dias", "JURIDICO", "JULIANA PAES", "NAO", "-", "Possível quitação", "EM ABERTO", "", "", "", "", "DELTA ENERGIA|558898|1/3", "", "", ""],
    ["REG-000109", "OMEGA TELECOM S.A.", "BOREALIS ALIMENTOS S.A.", "77.888.999/0001-11", "558899", "PED-9019", "2/3", 6200.00, 6200.00, "2026-02-28", "2026-03-28", 124, ">120 dias", "EM COBRANCA", "RAFAEL MONTEIRO", "SIM", "-", "Cobrança ativa", "EM ABERTO", "", "", "", "", "OMEGA TELECOM|558899|2/3", "", "", ""],
    ["REG-000110", "TELECOM CORP S.A.", "PRIMUS FARMA", "22.333.444/0001-66", "559000", "PED-9020", "1/2", 3100.00, 3100.00, "2026-05-15", "2026-06-15", 45, "31-60 dias", "NEGOCIACAO", "CAMILA FERREIRA", "SIM", "-", "Cobrança preventiva", "EM ABERTO", "", "", "", "", "TELECOM CORP|559000|1/2", "", "", ""]
]

SAMPLE_BI_DATA = [
    ["NEXA TELECOM", "NEXORA TECNOLOGIA LTDA", "12.345.678/0001-90", "558891", "PED-9011", "1/3", 1250.00, "2026-04-15"],
    ["TELECOM CORP", "SOLARIS ENGENHARIA", "98.765.432/0001-10", "558892", "PED-9012", "2/3", 3400.50, "2026-05-10"],
    ["VERTEX TELECOM", "VERTIS CONSULTORIA SA", "45.123.789/0001-55", "558893", "PED-9013", "1/1", 890.00, "2026-02-20"],
    ["DELTA ENERGIA", "KRYPTON INDÚSTRIAS S.A.", "33.444.555/0001-22", "558894", "PED-9014", "1/2", 14200.00, "2026-03-15"],
    ["OMEGA TELECOM S.A.", "ZAFIRA COMÉRCIO LTDA", "66.777.888/0001-33", "558895", "PED-9015", "2/2", 4500.00, "2026-06-01"],
    ["NEXA TELECOM", "ORBITAL LOGÍSTICA S.A.", "11.222.333/0001-44", "558896", "PED-9016", "3/3", 2300.00, "2026-04-01"],
    ["VERTEX TELECOM", "FENIX TRANSPORTES ME", "55.666.777/0001-88", "558897", "PED-9017", "1/1", 780.00, "2026-05-18"],
    ["OMEGA TELECOM S.A.", "BOREALIS ALIMENTOS S.A.", "77.888.999/0001-11", "558899", "PED-9019", "2/3", 6200.00, "2026-03-28"]
]

def ensure_seed_data(data_dir: str = "data") -> None:
    os.makedirs(data_dir, exist_ok=True)
    base_file = os.path.join(data_dir, "BASE_INADIMPLENCIA.xlsm")
    bi_file = os.path.join(data_dir, "RELATORIO_BI.xlsx")

    if not os.path.exists(base_file) or os.path.getsize(base_file) == 0:
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "BASE"
        ws.append(BASE_HEADERS)

        header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
        header_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for row in SAMPLE_BASE_DATA:
            ws.append(row)

        wb.save(base_file)

    if not os.path.exists(bi_file) or os.path.getsize(bi_file) == 0:
        wb_bi = openpyxl.Workbook()
        ws_bi = wb_bi.active
        ws_bi.title = "RELATORIO_BI"
        ws_bi.append(BI_HEADERS)

        header_fill_bi = PatternFill(start_color="274E13", end_color="274E13", fill_type="solid")
        header_font_bi = Font(name="Arial", size=10, bold=True, color="FFFFFF")
        for cell in ws_bi[1]:
            cell.fill = header_fill_bi
            cell.font = header_font_bi
            cell.alignment = Alignment(horizontal="center", vertical="center")

        for row in SAMPLE_BI_DATA:
            ws_bi.append(row)

        wb_bi.save(bi_file)
