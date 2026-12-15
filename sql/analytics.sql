-- =====================================================
-- FURNISHKA CRM LIFECYCLE ETL
-- SQL ANALYTICS
-- Reference Date: 2026-11-16
-- =====================================================


-- QUERY 1:
-- Count leads by lifecycle stage

SELECT
    lifecycle_stage,
    COUNT(*) AS total_leads
FROM lead_classification
GROUP BY lifecycle_stage
ORDER BY total_leads DESC;


-- =====================================================
-- QUERY 2:
-- Workload per team and priority

SELECT
    assigned_team,
    priority,
    COUNT(*) AS total_leads
FROM lead_classification
GROUP BY assigned_team, priority
ORDER BY assigned_team, priority;


-- =====================================================
-- QUERY 3:
-- Customer lifetime value in the next 90-day
-- renewal window.
--
-- Assumption:
-- CLV is calculated as the sum of recorded order
-- amounts for each customer.
-- =====================================================

SELECT
    l.lead_id,
    l.company,
    SUM(o.amount) AS customer_lifetime_value,
    MAX(o.contract_end_date) AS contract_end_date
FROM leads l
JOIN orders o
    ON l.lead_id = o.lead_id
WHERE o.contract_end_date >= '2026-11-16'
  AND o.contract_end_date <= '2027-02-14'
GROUP BY l.lead_id, l.company
ORDER BY customer_lifetime_value DESC;


-- =====================================================
-- QUERY 4:
-- Lead source with the best share of SQL-or-better
-- leads.
--
-- SQL-or-better includes:
-- SQL, Opportunity, Converted - Pending Order,
-- Customer Onboarding, Active Customer, Renewal Due.
-- =====================================================

SELECT
    l.source,
    COUNT(*) AS total_leads,

    SUM(
        CASE
            WHEN lc.lifecycle_stage IN (
                'SQL',
                'Opportunity',
                'Converted - Pending Order',
                'Customer Onboarding',
                'Active Customer',
                'Renewal Due'
            )
            THEN 1
            ELSE 0
        END
    ) AS sql_or_better_leads,

    ROUND(
        100.0 * SUM(
            CASE
                WHEN lc.lifecycle_stage IN (
                    'SQL',
                    'Opportunity',
                    'Converted - Pending Order',
                    'Customer Onboarding',
                    'Active Customer',
                    'Renewal Due'
                )
                THEN 1
                ELSE 0
            END
        ) / COUNT(*),
        2
    ) AS conversion_percentage

FROM leads l
JOIN lead_classification lc
    ON l.lead_id = lc.lead_id
GROUP BY l.source
ORDER BY conversion_percentage DESC;


-- =====================================================
-- QUERY 5:
-- Customers with high-severity open tickets,
-- ranked by customer value.
--
-- Open statuses: Open, Pending, Escalated
-- =====================================================

WITH customer_value AS (

    SELECT
        lead_id,
        SUM(amount) AS lifetime_value
    FROM orders
    GROUP BY lead_id

)

SELECT
    l.lead_id,
    l.company,
    t.ticket_id,
    t.status,
    t.severity,
    COALESCE(cv.lifetime_value, 0) AS customer_value

FROM tickets t

JOIN leads l
    ON t.lead_id = l.lead_id

JOIN customer_value cv
    ON l.lead_id = cv.lead_id

WHERE LOWER(TRIM(t.severity)) = 'high'
AND LOWER(TRIM(t.status)) IN (
    'open',
    'pending',
    'escalated'
)

ORDER BY customer_value DESC;