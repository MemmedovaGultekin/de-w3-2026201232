SELECT
    i.item_id,
    i.title,
    i.category,
    i.price
FROM dim_item AS i
LEFT JOIN fact_events AS f
    ON i.item_id = f.item_id
WHERE f.item_id IS NULL
ORDER BY i.item_id;
