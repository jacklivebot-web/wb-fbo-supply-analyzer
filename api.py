import requests
import time
from config import WB_BASE_URL, HEADERS

def _get(path, params=None, retries=3):
    url = f"{WB_BASE_URL}{path}"
    for attempt in range(retries):
        try:
            r = requests.get(url, headers=HEADERS, params=params, timeout=60)
            if r.status_code == 429:
                time.sleep(60)
                continue
            r.raise_for_status()
            return r.json()
        except requests.exceptions.RequestException:
            if attempt == retries - 1:
                raise
            time.sleep(5)
    return []

def fetch_incomes(date_from):
    """GET /api/v3/supplier/incomes"""
    data = _get("/api/v3/supplier/incomes", {"dateFrom": date_from})
    return data if isinstance(data, list) else []

def fetch_sales(date_from, flag=0):
    """GET /api/v1/supplier/sales"""
    data = _get("/api/v1/supplier/sales", {"dateFrom": date_from, "flag": flag})
    return data if isinstance(data, list) else []

def fetch_orders(date_from, flag=0):
    """GET /api/v1/supplier/orders"""
    data = _get("/api/v1/supplier/orders", {"dateFrom": date_from, "flag": flag})
    return data if isinstance(data, list) else []
