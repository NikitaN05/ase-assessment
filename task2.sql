-- =============================================================================
-- Task 2 — SQL (tables imported from customers.csv and plans.csv)
-- =============================================================================
-- EXACT headers — customers.csv row 1:
--   company_name,plan,api_calls_this_month,api_calls_last_month,last_active_date
-- EXACT headers — plans.csv row 1:
--   plan,monthly_api_limit
--
-- Query A reference date: 2024-03-11 → "last 30 days" inclusive from 2024-02-10.
-- =============================================================================

-- Query A: Active Enterprise clients
SELECT
    c.company_name,
    c.api_calls_this_month
FROM
    customers AS c
WHERE
    c.plan = 'Enterprise'
    AND c.last_active_date >= '2024-02-10'
ORDER BY
    c.api_calls_this_month DESC;


-- Query B: Usage change
SELECT
    c.company_name,
    c.api_calls_last_month,
    c.api_calls_this_month,
    CASE
        WHEN c.api_calls_last_month = 0 THEN NULL
        ELSE ROUND(
            100.0 * (c.api_calls_this_month - c.api_calls_last_month)
                / c.api_calls_last_month,
            1
        )
    END AS pct_change
FROM
    customers AS c
ORDER BY
    c.company_name;


-- Query C: Overage check
SELECT
    c.company_name,
    c.plan,
    c.api_calls_this_month,
    p.monthly_api_limit
FROM
    customers AS c
INNER JOIN plans AS p
    ON c.plan = p.plan
WHERE
    c.api_calls_this_month > p.monthly_api_limit
ORDER BY
    c.api_calls_this_month DESC;
