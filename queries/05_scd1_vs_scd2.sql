WITH scd2_rev AS (
    SELECT
        p.branch AS scd2_branch,
        ROUND(SUM(f.line_amount), 2) AS scd2_revenue
    FROM fact_events AS f
    JOIN dim_person AS p
        ON f.person_sk = p.person_sk
    GROUP BY p.branch
),
current_dim AS (
    SELECT
        person_id,
        branch AS current_branch,
        ROW_NUMBER() OVER (PARTITION BY person_id ORDER BY valid_from DESC, person_sk DESC) AS rn
    FROM dim_person
),
scd1_rev AS (
    SELECT
        c.current_branch AS scd1_branch,
        ROUND(SUM(f.line_amount), 2) AS scd1_revenue
    FROM fact_events AS f
    JOIN current_dim AS c
        ON f.person_id = c.person_id AND c.rn = 1
    GROUP BY c.current_branch
),
branches AS (
    SELECT scd2_branch AS branch FROM scd2_rev
    UNION
    SELECT scd1_branch AS branch FROM scd1_rev
)
SELECT
    b.branch,
    COALESCE(s2.scd2_revenue, 0.0) AS scd2_revenue,
    COALESCE(s1.scd1_revenue, 0.0) AS scd1_revenue,
    ROUND(COALESCE(s2.scd2_revenue, 0.0) - COALESCE(s1.scd1_revenue, 0.0), 2) AS diff_scd2_minus_scd1
FROM branches AS b
LEFT JOIN scd2_rev AS s2
    ON b.branch = s2.scd2_branch
LEFT JOIN scd1_rev AS s1
    ON b.branch = s1.scd1_branch
ORDER BY b.branch;
