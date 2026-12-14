# Memarlıq və Dizayn Qərarları (`DECISIONS.md`)

1. **DuckDB + SQLAlchemy seçimi:** Lokal analitik emal və sürətli `EXPLAIN ANALYZE` ölçmələri üçün fayl əsaslı DuckDB (`lab3_2026201232.duckdb`) seçildi, sorğular isə SQLAlchemy `text()` və `:param` bağlamaları ilə icra olundu.
2. **SCD Tip 2 yeniləmə strategiyası:** `fact_events.person_sk` sütununda `NOT NULL` və `FOREIGN KEY` məhdudiyyəti olduğu üçün `UPDATE ... SET person_sk = NULL` əvəzinə `fact_events` müvəqqəti droplanıb `dim_person` versiyaları yazıldıqdan sonra tarix aralığına görə (`event_date >= valid_from` və `valid_to IS NULL OR event_date <= valid_to`) yenidən yükləndi.
3. **Analitik vaxt açarı və məbləğ hesablanması:** `dim_date` üzərində `YYYYMMDD` formatlı `date_key` yaradıldı, `line_amount` isə `ROUND(price * quantity, 2)` kimi əvvəlcədən hesablanıb `fact_events` cədvəlinə yazıldı.
4. **İndeksləşdirmə qərarı:** `fact_events(person_id, event_date)` və `dim_person(person_id, valid_from, valid_to)` indeksləri tarix aralığı əsaslı `JOIN` sorğularının icra vaxtını `0.432s`-dən `0.0110s`-ə endirdi.
