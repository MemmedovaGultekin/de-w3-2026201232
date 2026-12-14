SELECT
    p.branch,
    p.plan,
    COUNT(*) AS cnt,
    ROUND(SUM(f.line_amount), 2) AS total_amount
FROM fact_events AS f
JOIN dim_person AS p
    ON f.person_id = p.person_id
   AND f.event_date >= p.valid_from
   AND (p.valid_to IS NULL OR f.event_date <= p.valid_to)
WHERE p.plan = 'premium'
GROUP BY p.branch, p.plan
ORDER BY total_amount DESC;
