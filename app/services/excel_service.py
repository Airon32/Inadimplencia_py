import os
import shutil
import hashlib
from datetime import datetime
from typing import List, Dict, Any, Tuple
import openpyxl
import pandas as pd
from app.config import get_settings
from app.services.seed_service import ensure_seed_data, BASE_HEADERS

def get_file_hash(filepath: str) -> str:
    if not os.path.exists(filepath):
        return ""
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def create_backup(filepath: str) -> str:
    settings = get_settings()
    os.makedirs(settings.backup_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    basename = os.path.basename(filepath)
    name, ext = os.path.splitext(basename)
    backup_filename = f"{name}_{timestamp}{ext}"
    backup_path = os.path.join(settings.backup_dir, backup_filename)
    shutil.copy2(filepath, backup_path)
    return backup_path

def read_base_data() -> Tuple[List[Dict[str, Any]], str]:
    settings = get_settings()
    filepath = settings.base_excel_path
    
    ensure_seed_data(os.path.dirname(filepath) or "data")
    
    file_hash = get_file_hash(filepath)
    
    wb = openpyxl.load_workbook(filepath, data_only=True, read_only=True)
    sheet_name = "BASE" if "BASE" in wb.sheetnames else wb.sheetnames[0]
    ws = wb[sheet_name]
    
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    
    if not rows:
        return [], file_hash
        
    headers = [str(h).strip() if h is not None else "" for h in rows[0]]
    records = []
    
    for row_idx, row_val in enumerate(rows[1:], start=2):
        if not any(row_val):
            continue
        row_dict = {"_row_num": row_idx}
        for col_idx, h in enumerate(headers):
            if col_idx < len(row_val):
                row_dict[h] = row_val[col_idx]
            else:
                row_dict[h] = ""
        records.append(row_dict)
        
    return records, file_hash

def read_bi_data(filepath: str = None) -> List[Dict[str, Any]]:
    settings = get_settings()
    bi_path = filepath or settings.default_bi_path
    
    ensure_seed_data(os.path.dirname(bi_path) or "data")
    
    wb = openpyxl.load_workbook(bi_path, data_only=True, read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    wb.close()
    
    if not rows:
        return []
        
    headers = [str(h).strip().upper() if h is not None else "" for h in rows[0]]
    bi_records = []
    
    for row_idx, row_val in enumerate(rows[1:], start=2):
        if not any(row_val):
            continue
        item = {"_bi_row_num": row_idx}
        for col_idx, h in enumerate(headers):
            if col_idx < len(row_val):
                item[h] = row_val[col_idx]
            else:
                item[h] = ""
        bi_records.append(item)
        
    return bi_records

def write_reconciliation_batch(
    updates: List[Dict[str, Any]],
    user_email: str,
    lote_id: str,
    bi_filename: str
) -> Tuple[bool, str, str, str]:
    """
    Writes reconciliation results to BASE_INADIMPLENCIA.xlsm in block.
    Returns: (success, backup_path, hash_before, hash_after)
    """
    settings = get_settings()
    filepath = settings.base_excel_path
    
    ensure_seed_data(os.path.dirname(filepath) or "data")
    
    hash_before = get_file_hash(filepath)
    backup_path = create_backup(filepath)
    
    wb = openpyxl.load_workbook(filepath, keep_vba=True)
    sheet_name = "BASE" if "BASE" in wb.sheetnames else wb.sheetnames[0]
    ws = wb[sheet_name]
    
    # Map header names to column index (1-based)
    header_map = {}
    for col_idx, cell in enumerate(ws[1], start=1):
        if cell.value:
            header_map[str(cell.value).strip()] = col_idx
            
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    date_str = datetime.now().strftime("%Y-%m-%d")
    
    for item in updates:
        row_num = item.get("_row_num")
        if not row_num:
            continue
            
        def set_val(col_name, val):
            if col_name in header_map:
                ws.cell(row=row_num, column=header_map[col_name], value=val)
                
        set_val("STATUS_PAGAMENTO", item.get("status_sugerido", "EM ABERTO"))
        set_val("CONFIANCA_CONCILIACAO", item.get("pontuacao", 0))
        set_val("MOTIVO_CONCILIACAO", item.get("motivo", ""))
        set_val("DATA_CONCILIACAO", date_str)
        set_val("USUARIO_CONCILIACAO", user_email)
        set_val("CHAVE_NORMALIZADA", item.get("chave_normalizada", ""))
        set_val("ARQUIVO_BI", bi_filename)
        set_val("LOTE_CONCILIACAO", lote_id)
        set_val("ATUALIZADO_EM", now_str)
        
    wb.save(filepath)
    wb.close()
    
    hash_after = get_file_hash(filepath)
    return True, backup_path, hash_before, hash_after
