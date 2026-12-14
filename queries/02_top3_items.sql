WITH monthly_item AS (
    SELECT
        d.year,
        d.month,
        i.item_id,
        i.title,
        i.category,
        ROUND(SUM(f.line_amount), 2) AS item_revenue,
        DENSE_RANK() OVER (
            PARTITION BY d.year, d.month
            ORDER BY SUM(f.line_amount) DESC, i.item_id ASC
        ) AS revenue_rank
    FROM fact_events AS f
    JOIN dim_date AS d
        ON f.date_key = d.date_key
    JOIN dim_item AS i
        ON f.item_id = i.item_id
    GROUP BY d.year, d.month, i.item_id, i.title, i.category
)
SELECT
    year,
    month,
    item_id,
    title,
    category,
    item_revenue,
    revenue_rank
FROM monthly_item
WHERE revenue_rank <= 3
ORDER BY year, month, revenue_rank, item_id;
