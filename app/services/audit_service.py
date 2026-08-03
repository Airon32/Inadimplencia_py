import os
import sqlite3
from datetime import datetime
from typing import List, Dict, Any, Optional
from app.config import get_settings

def get_db_path() -> str:
    settings = get_settings()
    os.makedirs(settings.logs_dir, exist_ok=True)
    return os.path.join(settings.logs_dir, "audit.db")

def init_audit_db():
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            user TEXT NOT NULL,
            role TEXT NOT NULL,
            event TEXT NOT NULL,
            lote TEXT,
            arquivo_bi TEXT,
            nf TEXT,
            status_anterior TEXT,
            status_novo TEXT,
            hash_anterior TEXT,
            hash_posterior TEXT,
            resultado TEXT NOT NULL,
            detalhes TEXT
        )
    """)
    conn.commit()
    conn.close()

def log_audit_event(
    user: str,
    role: str,
    event: str,
    resultado: str,
    lote: Optional[str] = None,
    arquivo_bi: Optional[str] = None,
    nf: Optional[str] = None,
    status_anterior: Optional[str] = None,
    status_novo: Optional[str] = None,
    hash_anterior: Optional[str] = None,
    hash_posterior: Optional[str] = None,
    detalhes: Optional[str] = None
):
    init_audit_db()
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT INTO audit_logs (
            timestamp, user, role, event, lote, arquivo_bi, nf,
            status_anterior, status_novo, hash_anterior, hash_posterior,
            resultado, detalhes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        timestamp, user, role, event, lote, arquivo_bi, nf,
        status_anterior, status_novo, hash_anterior, hash_posterior,
        resultado, detalhes
    ))
    conn.commit()
    conn.close()

def get_audit_logs(limit: int = 100, lote: Optional[str] = None, nf: Optional[str] = None) -> List[Dict[str, Any]]:
    init_audit_db()
    db_path = get_db_path()
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    query = "SELECT * FROM audit_logs WHERE 1=1"
    params = []
    
    if lote:
        query += " AND lote = ?"
        params.append(lote)
    if nf:
        query += " AND nf LIKE ?"
        params.append(f"%{nf}%")
        
    query += " ORDER BY id DESC LIMIT ?"
    params.append(limit)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    logs = [dict(row) for row in rows]
    conn.close()
    return logs
