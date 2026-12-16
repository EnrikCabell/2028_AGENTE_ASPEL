from pathlib import Path
import sqlite3

DB_PATH = Path("data/agente_aspel.db")

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    tax_id TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS import_batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    source_system TEXT NOT NULL,
    source_filename TEXT NOT NULL,
    source_sha256 TEXT NOT NULL,
    detected_encoding TEXT,
    detected_delimiter TEXT,
    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    row_count INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'REVIEW'
);

CREATE TABLE IF NOT EXISTS source_rows (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id INTEGER NOT NULL REFERENCES import_batches(id) ON DELETE CASCADE,
    row_number INTEGER NOT NULL,
    raw_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    source_account_code TEXT NOT NULL,
    source_account_name TEXT NOT NULL,
    account_type TEXT,
    nature TEXT,
    master_account_code TEXT,
    active INTEGER NOT NULL DEFAULT 1,
    UNIQUE(company_id, source_account_code)
);

CREATE TABLE IF NOT EXISTS periods (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fiscal_year INTEGER NOT NULL,
    period_number INTEGER NOT NULL,
    start_date TEXT,
    end_date TEXT,
    UNIQUE(fiscal_year, period_number)
);

CREATE TABLE IF NOT EXISTS trial_balance_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    batch_id INTEGER NOT NULL REFERENCES import_batches(id),
    company_id INTEGER NOT NULL REFERENCES companies(id),
    period_id INTEGER REFERENCES periods(id),
    account_id INTEGER REFERENCES accounts(id),
    source_account_code TEXT NOT NULL,
    opening_debit NUMERIC DEFAULT 0,
    opening_credit NUMERIC DEFAULT 0,
    debit NUMERIC DEFAULT 0,
    credit NUMERIC DEFAULT 0,
    closing_debit NUMERIC DEFAULT 0,
    closing_credit NUMERIC DEFAULT 0,
    currency TEXT DEFAULT 'MXN'
);

CREATE TABLE IF NOT EXISTS intercompany_partners (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_id INTEGER NOT NULL REFERENCES companies(id),
    counterparty_company_id INTEGER NOT NULL REFERENCES companies(id),
    relationship_type TEXT NOT NULL DEFAULT 'GROUP',
    UNIQUE(company_id, counterparty_company_id)
);

CREATE TABLE IF NOT EXISTS intercompany_matches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER REFERENCES periods(id),
    company_id INTEGER NOT NULL REFERENCES companies(id),
    counterparty_company_id INTEGER NOT NULL REFERENCES companies(id),
    reference TEXT,
    amount NUMERIC NOT NULL,
    match_status TEXT NOT NULL DEFAULT 'UNMATCHED',
    notes TEXT
);

CREATE TABLE IF NOT EXISTS consolidation_adjustments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    period_id INTEGER REFERENCES periods(id),
    adjustment_code TEXT NOT NULL,
    description TEXT NOT NULL,
    debit_account_master TEXT,
    credit_account_master TEXT,
    amount NUMERIC NOT NULL,
    status TEXT NOT NULL DEFAULT 'DRAFT',
    reviewed_by TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database():
    with get_connection() as connection:
        connection.executescript(SCHEMA)

def list_companies():
    with get_connection() as connection:
        return connection.execute(
            "SELECT id, code, name, tax_id, active FROM companies ORDER BY name"
        ).fetchall()

def add_company(code: str, name: str, tax_id: str = ""):
    with get_connection() as connection:
        connection.execute(
            "INSERT INTO companies (code, name, tax_id) VALUES (?, ?, ?)",
            (code.strip().upper(), name.strip(), tax_id.strip() or None),
        )
