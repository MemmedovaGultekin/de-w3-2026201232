# Lab 3 Hesabatı — `de-w3-2026201232` (`kitabxana`)

- **Tələbə ID:** `2026201232`
- **Domen:** `kitabxana` (`oxucu`, `kitab`, `götürmə`)
- **Filiallar:** `['Yasamal', 'Binəqədi', 'Nərimanov']`
- **Verilənlər bazası:** `lab3_2026201232.duckdb` (DuckDB + SQLAlchemy)

## 1. Ulduz Sxemi və Yükləmə
- `dim_date`: `332` sətir (`date_key` PK, `full_date` UNIQUE)
- `dim_person`: `800` ilkin sətir (`person_sk` PK, `person_id`, `branch`, `plan`, `valid_from`, `valid_to`, `is_current`)
- `dim_item`: `300` sətir (`item_id` PK, `category`, `price`)
- `fact_events`: `25000` sətir (`event_id` PK, `person_sk` FK, `item_id` FK, `date_key` FK, `line_amount`)

## 2. SCD Tip 2 Nəticələri (`scd2_w3.py`)
- Dəyişiklik faylı (`kitabxana_changes_2026201232.csv`) tətbiq edildikdən sonra `dim_person` cədvəlində cəmi `842` sətir yarandı.
- `fact_events` cədvəlindəki `25000` hadisə `event_date` aralığına uyğun `person_sk` versiyalarına bağlandı.
- Ən çox dəyişikliyi olan oxucu `person_id = 19` (`oxucu_19`) oldu (`2026-01-01..2026-06-30` aralığında `Binəqədi / premium`, `2026-07-01`-dən etibarən `Binəqədi / standart`).

## 3. Analitik SQL Sorğuları və İndeks Optimizasiyası
- `01_monthly_branch.sql`: Aylıq və filial üzrə götürmə sayı və ümumi məbləğ (`2026-01` üzrə Binəqədi: `746` hadisə / `41436.6`, Nərimanov: `772` / `41621.7`, Yasamal: `796` / `42528.83`).
- `02_top3_items.sql`: Hər ay üzrə gəlirə görə `DENSE_RANK()` ilə ilk 3 kitab.
- `03_monthly_growth.sql`: `LAG()` pəncərə funksiyası ilə filial üzrə aylıq artım faizi (`growth_pct`).
- `04_unused_items.sql`: `LEFT JOIN` ilə heç vaxt götürülməmiş kitabların siyahısı.
- `05_scd1_vs_scd2.sql`: SCD Tip 2 ilə son vəziyyət (SCD Tip 1) üzrə filial gəlir fərqləri (`Binəqədi: -3932.99`, `Nərimanov: +4697.2`, `Yasamal: -764.21`).
- `06_explain_analyze.sql`: İndekslərdən əvvəl sorğunun icra müddəti `0.432s` idi; `(person_id, event_date)` və `(person_id, valid_from, valid_to)` indeksləri yaradıldıqdan sonra `0.0110s`-ə düşdü.

## 4. SQL Injection Testi (`sqli_w3.py`)
- `1 OR 1=1` dəyəri SQLAlchemy parametrli sorğusuna (`:pid`) ötürüldükdə nəticə qaytarmadı (`0` sətir), birbaşa string birləşdirmədə isə şərt həmişə doğru işləyərək cədvəldəki bütün `842` sətri qaytardı.
