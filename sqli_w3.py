import duckdb
from sqlalchemy import create_engine, text

DB_PATH = "lab3_2026201232.duckdb"
payload = "1 OR 1=1"

print("=== 6. SQL INJECTION TESTI ===")
print(f"Test daxiletmə (payload): {payload!r}")

engine = create_engine(f"duckdb:///{DB_PATH}")
try:
    with engine.connect() as conn:
        try:
            safe_rows = conn.execute(
                text("SELECT person_id, name, branch, plan FROM dim_person WHERE person_id = :pid"),
                {"pid": payload},
            ).fetchall()
            print(f"Parametrli sorğu nəticəsi (sətir sayı): {len(safe_rows)}")
        except Exception as exc:
            print(f"Parametrli sorğu bloklandı (xəta): {type(exc).__name__} -> '1 OR 1=1' INT32 deyil")
finally:
    engine.dispose()

con = duckdb.connect(DB_PATH)
try:
    unsafe_sql = f"SELECT person_id, name, branch, plan FROM dim_person WHERE person_id = {payload}"
    unsafe_rows = con.execute(unsafe_sql).fetchall()
    print(f"String-concat sorğu nəticəsi (sətir sayı): {len(unsafe_rows)}")
    print(f"İlk 3 sətir: {unsafe_rows[:3]}")
finally:
    con.close()
