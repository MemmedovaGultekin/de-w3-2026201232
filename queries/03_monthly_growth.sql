WITH branch_monthly AS (
    SELECT
        f.branch,
        d.year,
        d.month,
        ROUND(SUM(f.line_amount), 2) AS revenue
    FROM fact_events AS f
    JOIN dim_date AS d
        ON f.date_key = d.date_key
    GROUP BY f.branch, d.year, d.month
),
with_prev AS (
    SELECT
        branch,
        year,
        month,
        revenue,
        LAG(revenue) OVER (
            PARTITION BY branch
            ORDER BY year, month
        ) AS prev_revenue
    FROM branch_monthly
)
SELECT
    branch,
    year,
    month,
    revenue,
    prev_revenue,
    CASE
        WHEN prev_revenue IS NULL OR prev_revenue = 0 THEN NULL
        ELSE ROUND(((revenue - prev_revenue) / prev_revenue) * 100.0, 2)
    END AS growth_pct
FROM with_prev
ORDER BY branch, year, month;
