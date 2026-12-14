import duckdb

DB_PATH = "lab3_2026201232.duckdb"
con = duckdb.connect(DB_PATH)

files = [
    ("5a (01_monthly_branch.sql)", "queries/01_monthly_branch.sql"),
    ("5b (02_top3_items.sql)", "queries/02_top3_items.sql"),
    ("5c (03_monthly_growth.sql)", "queries/03_monthly_growth.sql"),
    ("5d (04_unused_items.sql)", "queries/04_unused_items.sql"),
    ("5e (05_scd1_vs_scd2.sql)", "queries/05_scd1_vs_scd2.sql"),
]

for label, path in files:
    print(f"=== {label} ===")
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    for r in con.execute(sql).fetchmany(5):
        print(r)

with open("queries/06_explain_analyze.sql", "r", encoding="utf-8") as f:
    slow_sql = f.read()

print("=== 5f BEFORE INDEX: EXPLAIN ANALYZE ===")
print(con.execute(f"EXPLAIN ANALYZE {slow_sql}").fetchall()[0][1])

con.execute("CREATE INDEX IF NOT EXISTS idx_fact_person_date ON fact_events(person_id, event_date)")
con.execute("CREATE INDEX IF NOT EXISTS idx_dim_person_lookup ON dim_person(person_id, valid_from, valid_to)")

print("=== 5f AFTER INDEX: EXPLAIN ANALYZE ===")
print(con.execute(f"EXPLAIN ANALYZE {slow_sql}").fetchall()[0][1])
con.close()
