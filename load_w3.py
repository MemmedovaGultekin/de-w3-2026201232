import csv
from datetime import date, timedelta
import duckdb
from sqlalchemy import create_engine, text

SID = 2026201232
DOM = "kitabxana"
DB_PATH = f"lab3_{SID}.duckdb"

with open("schema.sql", "r", encoding="utf-8") as f:
    ddl_sql = f.read()

con = duckdb.connect(DB_PATH)
for stmt in [s.strip() for s in ddl_sql.split(";") if s.strip()]:
    con.execute(stmt)
con.close()

engine = create_engine(f"duckdb:///{DB_PATH}")

with open(f"{DOM}_people_{SID}.csv", "r", encoding="utf-8") as f:
    people_rows = [
        {
            "person_sk": int(r["person_id"]),
            "person_id": int(r["person_id"]),
            "name": r["name"],
            "branch": r["branch"],
            "plan": r["plan"],
            "valid_from": "2026-01-01",
            "valid_to": None,
            "is_current": True,
        }
        for r in csv.DictReader(f)
    ]

with open(f"{DOM}_items_{SID}.csv", "r", encoding="utf-8") as f:
    items_rows = [
        {
            "item_id": int(r["item_id"]),
            "title": r["title"],
            "category": r["category"],
            "price": float(r["price"]),
        }
        for r in csv.DictReader(f)
    ]
price_map = {x["item_id"]: x["price"] for x in items_rows}

with open(f"{DOM}_events_{SID}.csv", "r", encoding="utf-8") as f:
    raw_events = list(csv.DictReader(f))

min_dt = min(date.fromisoformat(r["event_date"]) for r in raw_events)
max_dt = max(date.fromisoformat(r["event_date"]) for r in raw_events)

date_rows = []
cur = min_dt
while cur <= max_dt:
    dk = int(cur.strftime("%Y%m%d"))
    date_rows.append(
        {
            "date_key": dk,
            "full_date": cur.isoformat(),
            "year": cur.year,
            "month": cur.month,
            "day": cur.day,
            "month_name": cur.strftime("%B"),
            "day_of_week": cur.strftime("%A"),
        }
    )
    cur += timedelta(days=1)

events_rows = []
for r in raw_events:
    ev_dt = date.fromisoformat(r["event_date"])
    iid = int(r["item_id"])
    qty = int(r["quantity"])
    pid = int(r["person_id"])
    events_rows.append(
        {
            "event_id": int(r["event_id"]),
            "person_sk": pid,
            "person_id": pid,
            "item_id": iid,
            "date_key": int(ev_dt.strftime("%Y%m%d")),
            "branch": r["branch"],
            "event_date": ev_dt.isoformat(),
            "quantity": qty,
            "line_amount": round(price_map[iid] * qty, 2),
        }
    )

with engine.begin() as conn:
    conn.execute(text("DELETE FROM fact_events"))
    conn.execute(text("DELETE FROM dim_person"))
    conn.execute(text("DELETE FROM dim_item"))
    conn.execute(text("DELETE FROM dim_date"))

    conn.execute(
        text(
            """
            INSERT INTO dim_date (date_key, full_date, year, month, day, month_name, day_of_week)
            VALUES (:date_key, :full_date, :year, :month, :day, :month_name, :day_of_week)
            """
        ),
        date_rows,
    )
    conn.execute(
        text(
            """
            INSERT INTO dim_person (person_sk, person_id, name, branch, plan, valid_from, valid_to, is_current)
            VALUES (:person_sk, :person_id, :name, :branch, :plan, :valid_from, :valid_to, :is_current)
            """
        ),
        people_rows,
    )
    conn.execute(
        text(
            """
            INSERT INTO dim_item (item_id, title, category, price)
            VALUES (:item_id, :title, :category, :price)
            """
        ),
        items_rows,
    )
    conn.execute(
        text(
            """
            INSERT INTO fact_events (event_id, person_sk, person_id, item_id, date_key, branch, event_date, quantity, line_amount)
            VALUES (:event_id, :person_sk, :person_id, :item_id, :date_key, :branch, :event_date, :quantity, :line_amount)
            """
        ),
        events_rows,
    )

with engine.connect() as conn:
    for tbl in ["dim_date", "dim_person", "dim_item", "fact_events"]:
        cnt = conn.execute(text(f"SELECT COUNT(*) FROM {tbl}")).scalar()
        print(f"{tbl}: {cnt} sətir")
