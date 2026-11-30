WITH sampled AS MATERIALIZED (
    SELECT *
    FROM customers TABLESAMPLE SYSTEM (0.1)
    LIMIT 1
),
fallback AS MATERIALIZED (
    SELECT *
    FROM customers
    WHERE NOT EXISTS (SELECT 1 FROM sampled)
    ORDER BY RANDOM()
    LIMIT 1
)
SELECT * FROM sampled

UNION ALL

SELECT * FROM fallback;