# Business Decisions and Assumptions

## 1. Reference Date

The fixed reference date is November 16, 2026.

This avoids inconsistent results when the pipeline is executed on different dates.

## 2. Lead Scoring

Activity weights are assigned according to engagement strength:

- Web visit: 1
- Email open: 2
- Form submission: 5
- Call: 5
- Meeting: 8
- Demo request: 10

The MQL threshold is 20.

## 3. Business Assumptions

1. Organizations with at least 500 employees are classified as enterprise accounts.
2. A customer purchase within 30 days requires onboarding.
3. Contracts expiring within 90 days are routed to Renewals.
4. Expired customer contracts are routed to Win-back.
5. Leads created more than 90 days before the reference date with scores below the MQL threshold are considered dormant.
6. Open, Pending and Escalated tickets are treated as open ticket statuses.
7. High-severity open tickets take precedence over normal team assignment and are routed to Service.

## 4. Customer Lifetime Value

Customer lifetime value in the analytics query is calculated using the sum of recorded order amounts.

This represents historical recorded order value and is not a prediction of future revenue.

## 5. Data Quality Decisions

- Emails are normalized for consistent matching.
- Duplicate leads are merged.
- Duplicate activities are removed.
- Child records are mapped to the retained lead identifier.
- Orphan activities, orders and tickets are quarantined.
- Invalid records are retained in the rejection output with reasons rather than silently discarded.
- Future-dated activities and orders are excluded from applicable calculations.

## 6. Questions to Confirm with Business Stakeholders

1. Is 500 employees the correct enterprise-account threshold?
2. Should the renewal window be 90 days?
3. Should onboarding last 30 days after purchase?
4. Should disqualified leads be considered for reactivation?
5. Should customer lifetime value include refunds, discounts or only recorded order amounts?
6. Should high-severity support tickets always override sales and renewal ownership?