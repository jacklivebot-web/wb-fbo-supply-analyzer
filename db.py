import sqlite3
import os
from config import DB_PATH

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS incomes (
            income_id INTEGER,
            number TEXT,
            date TEXT,
            supplier_article TEXT,
            nm_id INTEGER,
            tech_size TEXT,
            barcode TEXT,
            quantity INTEGER,
            quantity_full INTEGER,
            warehouse_name TEXT,
            last_change_date TEXT,
            PRIMARY KEY (income_id, nm_id, tech_size, barcode)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            srid TEXT PRIMARY KEY,
            date TEXT,
            last_change_date TEXT,
            income_id INTEGER,
            supplier_article TEXT,
            nm_id INTEGER,
            tech_size TEXT,
            barcode TEXT,
            operation_type TEXT,
            is_cancel INTEGER,
            finished_price REAL,
            for_pay REAL,
            sale_id TEXT
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS remains (
            nm_id INTEGER,
            tech_size TEXT,
            barcode TEXT,
            warehouse_name TEXT,
            quantity INTEGER,
            updated_at TEXT,
            PRIMARY KEY (nm_id, tech_size, warehouse_name)
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS supply_analytics (
            income_id INTEGER,
            supplier_article TEXT,
            nm_id INTEGER,
            tech_size TEXT,
            accepted_qty INTEGER,
            sold_qty INTEGER,
            return_qty INTEGER,
            unsold_qty INTEGER,
            last_sale_date TEXT,
            days_without_sale INTEGER,
            current_stock INTEGER,
            flag TEXT,
            updated_at TEXT,
            PRIMARY KEY (income_id, nm_id, tech_size)
        )
    ''')

    conn.commit()
    conn.close()
