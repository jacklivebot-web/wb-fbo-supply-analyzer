import sqlite3
import datetime
from db import init_db
from api import fetch_incomes, fetch_sales
from config import DB_PATH

def parse_date(v):
    if not v:
        return None
    if isinstance(v, datetime.date):
        return v.isoformat()
    if isinstance(v, str):
        return v[:10] if 'T' in v else v
    return str(v)

def save_incomes(data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for row in data:
        c.execute('''
            INSERT OR REPLACE INTO incomes
            (income_id, number, date, supplier_article, nm_id, tech_size, barcode, quantity, quantity_full, warehouse_name, last_change_date)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        ''', (
            row.get('incomeId'),
            row.get('number'),
            parse_date(row.get('date')),
            row.get('supplierArticle'),
            row.get('nmId'),
            row.get('techSize'),
            row.get('barcode'),
            row.get('quantity', 0),
            row.get('quantityFull', 0),
            row.get('warehouseName'),
            parse_date(row.get('lastChangeDate'))
        ))
    conn.commit()
    conn.close()
    print(f"[incomes] Saved {len(data)} rows")

def save_sales(data):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    for row in data:
        sale_id = str(row.get('saleID', ''))
        # Определяем тип операции: sale начинается с S, return с R
        operation = 'return' if sale_id.startswith('R') else 'sale'
        c.execute('''
            INSERT OR REPLACE INTO sales
            (srid, date, last_change_date, income_id, supplier_article, nm_id, tech_size, barcode, operation_type, is_cancel, finished_price, for_pay, sale_id)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''', (
            row.get('srid'),
            parse_date(row.get('date')),
            parse_date(row.get('lastChangeDate')),
            row.get('incomeID'),
            row.get('supplierArticle'),
            row.get('nmId'),
            row.get('techSize'),
            row.get('barcode'),
            operation,
            1 if row.get('isCancel') else 0,
            row.get('finishedPrice', 0),
            row.get('forPay', 0),
            sale_id
        ))
    conn.commit()
    conn.close()
    print(f"[sales] Saved {len(data)} rows")

def run_sync():
    init_db()
    date_from = "2024-01-01"
    incomes = fetch_incomes(date_from)
    save_incomes(incomes)
    sales = fetch_sales(date_from)
    save_sales(sales)
    print("[sync] Done")
