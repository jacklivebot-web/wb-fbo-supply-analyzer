import sqlite3
import datetime
from config import DB_PATH, DAYS_IDLE_THRESHOLD

def build_analytics():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    today = datetime.date.today().isoformat()

    c.execute("DELETE FROM supply_analytics")

    c.execute('''
        INSERT INTO supply_analytics
        SELECT
            i.income_id,
            i.supplier_article,
            i.nm_id,
            i.tech_size,
            IFNULL(i.quantity, 0) AS accepted_qty,
            IFNULL(s.sold_qty, 0) AS sold_qty,
            IFNULL(r.return_qty, 0) AS return_qty,
            IFNULL(i.quantity, 0) - IFNULL(s.sold_qty, 0) + IFNULL(r.return_qty, 0) AS unsold_qty,
            s.last_sale_date,
            CASE
                WHEN s.last_sale_date IS NOT NULL THEN julianday(?) - julianday(s.last_sale_date)
                WHEN i.date IS NOT NULL THEN julianday(?) - julianday(i.date)
                ELSE NULL
            END AS days_without_sale,
            IFNULL(w.current_stock, 0) AS current_stock,
            CASE
                WHEN (IFNULL(i.quantity, 0) - IFNULL(s.sold_qty, 0) + IFNULL(r.return_qty, 0)) > 0
                 AND (CASE WHEN s.last_sale_date IS NOT NULL THEN julianday(?) - julianday(s.last_sale_date)
                           WHEN i.date IS NOT NULL THEN julianday(?) - julianday(i.date) ELSE 999 END) > ?
                 AND IFNULL(w.current_stock, 0) > 0
                THEN '🟡 Залежь'
                ELSE '✅ Норма'
            END AS flag,
            ?
        FROM incomes i
        LEFT JOIN (
            SELECT income_id, nm_id, tech_size, COUNT(*) AS sold_qty, MAX(date) AS last_sale_date
            FROM sales WHERE operation_type = 'sale' AND is_cancel = 0
            GROUP BY income_id, nm_id, tech_size
        ) s ON i.income_id = s.income_id AND i.nm_id = s.nm_id AND i.tech_size = s.tech_size
        LEFT JOIN (
            SELECT income_id, nm_id, tech_size, COUNT(*) AS return_qty
            FROM sales WHERE operation_type = 'return'
            GROUP BY income_id, nm_id, tech_size
        ) r ON i.income_id = r.income_id AND i.nm_id = r.nm_id AND i.tech_size = r.tech_size
        LEFT JOIN (
            SELECT nm_id, tech_size, SUM(quantity) AS current_stock
            FROM remains GROUP BY nm_id, tech_size
        ) w ON i.nm_id = w.nm_id AND i.tech_size = w.tech_size
    ''', (today, today, today, today, DAYS_IDLE_THRESHOLD, today))

    conn.commit()

    # CSV export
    import csv
    c.execute("SELECT * FROM supply_analytics ORDER BY days_without_sale DESC")
    rows = c.fetchall()
    headers = [d[0] for d in c.description]
    with open("wb_supply_report.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(headers)
        w.writerows(rows)

    print(f"[analytics] Built {len(rows)} rows, exported to wb_supply_report.csv")
    conn.close()
