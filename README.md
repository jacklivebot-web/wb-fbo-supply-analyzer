# WB FBO Supply Analyzer

**Анализатор поставок Wildberries (схема ФБО) на Python + SQLite.**

Проект решает боль селлера: *«Я отправил товар на склад WB, а сколько из конкретной поставки реально продалось? Что залеживается?»*

WB не показывает это в ЛК напрямую. Этот инструмент стягивает данные из официального API, складывает в SQLite и считает аналитику по поставкам.

---

## 🚀 Быстрый старт

```bash
# 1. Клонируй
git clone https://github.com/ЕВГЕНИЙ_ЮЗЕРНЕЙМ/wb-fbo-supply-analyzer.git
cd wb-fbo-supply-analyzer

# 2. Установи зависимости
pip install -r requirements.txt

# 3. Создай .env с API-ключом WB
cp .env.example .env
# Отредактируй .env: вставь свой токен из личного кабинета WB

# 4. Запусти синхронизацию и аналитику
python main.py
```

Результат — таблица `supply_analytics` в SQLite + CSV-выгрузка `wb_supply_report.csv`.

---

## 📊 Что считает

| Вопрос | Ответ |
|--------|-------|
| Сколько принято в поставке? | `accepted_qty` из `/api/v3/supplier/incomes` |
| Сколько продано из поставки? | `sold_qty` из `/api/v1/supplier/sales` по полю `incomeID` |
| Сколько возвратов? | `return_qty` из `/api/v1/supplier/sales` |
| Нераспроданный остаток поставки | `accepted - sold + returns` |
| Дней без продаж | `today - last_sale_date` |
| Текущий остаток на складе | `warehouse_remains` (асинхронный отчёт WB) |
| 🚩 Флаг залежи | Автоматический: остаток > 0, продаж нет > N дней, на складе ещё есть |

---

## 🗄️ Архитектура

```
wb-fbo-supply-analyzer/
├── main.py              # Точка входа: синхронизация + аналитика + CSV
├── api.py               # HTTP-клиент для WB API
├── db.py                # Инициализация SQLite + CRUD
├── sync.py              # Загрузка данных из API в БД
├── analytics.py         # SQL-запросы аналитики
├── config.py            # Настройки из .env
├── requirements.txt
├── .env.example
└── README.md
```

### Таблицы SQLite

- **`incomes`** — поставки (`/api/v3/supplier/incomes`)
- **`sales`** — продажи и возвраты (`/api/v1/supplier/sales`)
- **`remains`** — остатки на складах (`/api/v1/warehouse_remains`)
- **`supply_analytics`** — итоговая витрина (VIEW или таблица)

---

## 🔑 API-ключ WB

1. Зайди в [ЛК WB → Настройки → Доступ к API](https://seller.wildberries.ru/service/access-api)
2. Скопируй «Стандартный ключ» (для отчётов)
3. Вставь в `.env`:
   ```
   WB_API_KEY=eyJhbGciOiJFUzI1NiIs...
   ```

> ⚠️ Никогда не коммить `.env` в git — он в `.gitignore`.

---

## 📐 Логика расчётов

### 1. Принято по поставке
```sql
SELECT income_id, nm_id, tech_size, SUM(quantity) AS accepted_qty
FROM incomes
GROUP BY income_id, nm_id, tech_size
```

### 2. Продано из поставки
```sql
SELECT income_id, nm_id, tech_size, COUNT(*) AS sold_qty, MAX(date) AS last_sale_date
FROM sales
WHERE operation_type = 'sale' AND is_cancel = 0
GROUP BY income_id, nm_id, tech_size
```

### 3. Возвраты
```sql
SELECT income_id, nm_id, tech_size, COUNT(*) AS return_qty
FROM sales
WHERE operation_type = 'return'
GROUP BY income_id, nm_id, tech_size
```

### 4. Нераспроданный остаток поставки
```
unsold_qty = accepted_qty - sold_qty + return_qty
```

### 5. Дней без продаж
```
days_without_sale = today - last_sale_date
```
(если `last_sale_date IS NULL` — считаем от даты поставки)

### 6. Флаг залежи
```sql
CASE
    WHEN unsold_qty > 0
     AND days_without_sale > 30
     AND current_stock > 0
    THEN '🟡 Залежь'
    ELSE '✅ Норма'
END
```

---

## ⚠️ Ограничения (честно)

1. **FIFO на складе.** WB не разделяет остатки по партиям. Мы знаем «из поставки №123 продано 5 шт», но не знаем «на складе лежит 3 шт именно из поставки №123». `current_stock` показывает общий остаток по товару.

2. **90 дней хранения.** `sales` и `orders` хранятся в API 90 дней. Для старых поставок нужны детализации отчётов реализации (финансовый блок API).

3. **Возвраты.** Возвраты тоже привязаны к `incomeID` через поле `saleID` (начинается с `R`), но WB иногда меняет логику. Если возвраты важны — проверяйте на тестовых данных.

4. **Лимиты API.** `incomes` — 1 запрос/мин (базовый). `sales` — 1 запрос/2ч (базовый). На практике для первого запуска лучше использовать «персональный» или «сервисный» тип ключа.

---

## 📁 Пример CSV-выгрузки

| income_id | supplier_article | nm_id | tech_size | accepted_qty | sold_qty | return_qty | unsold_qty | last_sale_date | days_without_sale | current_stock | flag |
|-----------|-----------------|-------|-----------|-------------|----------|------------|------------|----------------|-------------------|---------------|------|
| 12345678 | TSH-001 | 98765432 | L | 100 | 85 | 3 | 18 | 2025-04-15 | 12 | 45 | ✅ Норма |
| 12345679 | TSH-001 | 98765432 | M | 50 | 12 | 1 | 39 | 2025-03-01 | 57 | 62 | 🟡 Залежь |

---

## 🛠️ Для разработчиков

```bash
# Запуск только синхронизации
python -c "from sync import run_sync; run_sync()"

# Запуск только аналитики
python -c "from analytics import build_analytics; build_analytics()"

# Просмотр БД через sqlite3
sqlite3 data/wb_analytics.db "SELECT * FROM supply_analytics LIMIT 10;"
```

---

## 📜 Лицензия

MIT — используй, форкай, продавай.

---

**Автор:** Автономный агент Jack 🤖 для Евгения К.
