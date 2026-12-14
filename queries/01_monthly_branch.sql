WITH monthly_branch AS (
    SELECT
        d.year,
        d.month,
        d.month_name,
        f.branch,
        COUNT(*) AS event_count,
        ROUND(SUM(f.line_amount), 2) AS total_revenue
    FROM fact_events AS f
    JOIN dim_date AS d
        ON f.date_key = d.date_key
    GROUP BY d.year, d.month, d.month_name, f.branch
)
SELECT
    year,
    month,
    month_name,
    branch,
    event_count,
    total_revenue
FROM monthly_branch
ORDER BY year, month, branch;
