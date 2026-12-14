import csv
from datetime import date, timedelta
import duckdb
from sqlalchemy import create_engine, text

SID = 2026201232
DOM = "kitabxana"
DB_PATH = f"lab3_{SID}.duckdb"

with open(f"{DOM}_people_{SID}.csv", "r", encoding="utf-8") as f:
    people = list(csv.DictReader(f))

with open(f"{DOM}_items_{SID}.csv", "r", encoding="utf-8") as f:
    items = list(csv.DictReader(f))
price_map = {int(x["item_id"]): float(x["price"]) for x in items}

with open(f"{DOM}_events_{SID}.csv", "r", encoding="utf-8") as f:
    raw_events = list(csv.DictReader(f))

with open(f"{DOM}_changes_{SID}.csv", "r", encoding="utf-8") as f:
    changes = list(csv.DictReader(f))

changes_by_person = {}
for ch in changes:
    pid = int(ch["person_id"])
    changes_by_person.setdefault(pid, []).append(ch)

for pid in changes_by_person:
    changes_by_person[pid].sort(key=lambda x: x["changed_at"])

scd_rows = []
next_sk = 1

for p in people:
    pid = int(p["person_id"])
    name = p["name"]
    cur_branch = p["branch"]
    cur_plan = p["plan"]
    cur_from = date.fromisoformat("2026-01-01")
    p_changes = changes_by_person.get(pid, [])

    if not p_changes:
        scd_rows.append(
            {
                "person_sk": next_sk,
                "person_id": pid,
                "name": name,
                "branch": cur_branch,
                "plan": cur_plan,
                "valid_from": cur_from.isoformat(),
                "valid_to": None,
                "is_current": True,
            }
        )
        next_sk += 1
    else:
        for ch in p_changes:
            chg_dt = date.fromisoformat(ch["changed_at"])
            end_dt = chg_dt - timedelta(days=1)
            if end_dt < cur_from:
                end_dt = cur_from
            scd_rows.append(
                {
                    "person_sk": next_sk,
                    "person_id": pid,
                    "name": name,
                    "branch": cur_branch,
                    "plan": cur_plan,
                    "valid_from": cur_from.isoformat(),
                    "valid_to": end_dt.isoformat(),
                    "is_current": False,
                }
            )
            next_sk += 1
            cur_branch = ch["new_branch"]
            cur_plan = ch["new_plan"]
            cur_from = chg_dt

        scd_rows.append(
            {
                "person_sk": next_sk,
                "person_id": pid,
                "name": name,
                "branch": cur_branch,
                "plan": cur_plan,
                "valid_from": cur_from.isoformat(),
                "valid_to": None,
                "is_current": True,
            }
        )
        next_sk += 1

def find_person_sk(pid, ev_dt):
    for r in scd_rows:
        if r["person_id"] == pid:
            vf = date.fromisoformat(r["valid_from"])
            vt = date.fromisoformat(r["valid_to"]) if r["valid_to"] else None
            if ev_dt >= vf and (vt is None or ev_dt <= vt):
                return r["person_sk"]
    return pid

events_rows = []
for r in raw_events:
    ev_dt = date.fromisoformat(r["event_date"])
    pid = int(r["person_id"])
    iid = int(r["item_id"])
    qty = int(r["quantity"])
    events_rows.append(
        {
            "event_id": int(r["event_id"]),
            "person_sk": find_person_sk(pid, ev_dt),
            "person_id": pid,
            "item_id": iid,
            "date_key": int(ev_dt.strftime("%Y%m%d")),
            "branch": r["branch"],
            "event_date": ev_dt.isoformat(),
            "quantity": qty,
            "line_amount": round(price_map[iid] * qty, 2),
        }
    )

with open("schema.sql", "r", encoding="utf-8") as f:
    ddl_parts = [s.strip() for s in f.read().split(";") if s.strip()]
fact_ddl = [s for s in ddl_parts if "fact_events" in s][0]

con = duckdb.connect(DB_PATH)
con.execute("DROP TABLE IF EXISTS fact_events")
con.execute("DELETE FROM dim_person")
con.close()

engine = create_engine(f"duckdb:///{DB_PATH}")

with engine.begin() as conn:
    conn.execute(
        text(
            """
            INSERT INTO dim_person (person_sk, person_id, name, branch, plan, valid_from, valid_to, is_current)
            VALUES (:person_sk, :person_id, :name, :branch, :plan, :valid_from, :valid_to, :is_current)
            """
        ),
        scd_rows,
    )
    conn.execute(text(fact_ddl))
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
    top_pid = conn.execute(
        text(
            """
            SELECT person_id
            FROM dim_person
            GROUP BY person_id
            ORDER BY COUNT(*) DESC, person_id ASC
            LIMIT 1
            """
        )
    ).scalar()

    print(f"Ümumi dim_person sətir sayı: {len(scd_rows)}")
    print(f"Ümumi fact_events sətir sayı: {len(events_rows)}")
    print(f"Ən çox dəyişikliyi olan oxucu (person_id): {top_pid}")
    rows = conn.execute(
        text(
            """
            SELECT person_sk, person_id, name, branch, plan, valid_from, valid_to, is_current
            FROM dim_person
            WHERE person_id = :pid
            ORDER BY valid_from, person_sk
            """
        ),
        {"pid": top_pid},
    ).fetchall()
    for r in rows:
        print(r)
