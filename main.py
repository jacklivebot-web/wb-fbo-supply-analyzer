from db import init_db
from sync import run_sync
from analytics import build_analytics

if __name__ == "__main__":
    init_db()
    run_sync()
    build_analytics()
    print("✅ Готово! Смотри wb_supply_report.csv и data/wb_analytics.db")
