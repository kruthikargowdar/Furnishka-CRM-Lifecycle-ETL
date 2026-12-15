# CRM Lifecycle Design

## 1. Objective

The objective of this pipeline is to classify CRM leads into lifecycle stages and assign each lead to the appropriate business team for follow-up.

The pipeline uses a fixed reference date of November 16, 2026, to ensure consistent and reproducible results.

## 2. Lifecycle Stages

| Lifecycle Stage | Entry Condition | Assigned Team |
|---|---|---|
| New Lead | No higher-priority condition applies | Marketing Nurture |
| MQL | Lead score meets or exceeds 20 | Marketing Nurture |
| SQL | Lead status is Qualified | Inside Sales / Enterprise Sales |
| Opportunity | Active opportunity exists | Inside Sales / Enterprise Sales |
| Converted - Pending Order | Converted lead without a valid order | Inside Sales / Enterprise Sales |
| Customer Onboarding | Recent customer purchase within 30 days | Customer Success (Onboarding) |
| Active Customer | Existing customer with an active contract | Account Management |
| Renewal Due | Contract expires within 90 days | Renewals |
| Win-back | Lost lead or expired customer contract | Win-back |
| Dormant | Older lead with insufficient engagement | Reactivation |
| Closed / Disqualified | Lead is disqualified | Reactivation |

## 3. Team Assignment Rules

- Inside Sales handles qualified leads and opportunities from smaller organizations.
- Enterprise Sales handles qualified leads and opportunities with at least 500 employees.
- Marketing Nurture handles new leads and marketing-qualified leads.
- Customer Success (Onboarding) handles recent customer purchases.
- Account Management handles existing customers.
- Renewals handles customers whose contracts expire within 90 days.
- Win-back handles lost leads and customers with expired contracts.
- Reactivation handles dormant and disqualified leads.
- Service handles leads with open high-severity support tickets.

## 4. Routing Precedence

The pipeline applies the following precedence:

1. Existing customer conditions.
2. Active opportunity.
3. Qualified lead.
4. Converted lead without an order.
5. Lost or disqualified lead.
6. Marketing-qualified lead.
7. Dormant lead.
8. New lead.

A high-severity open support ticket overrides the assigned team and routes the lead to Service.

An active negotiation opportunity receives High priority.

## 5. Priority Assignment

| Condition | Priority |
|---|---|
| High-severity open ticket | High |
| Negotiation opportunity | High |
| Renewal due | High |
| Lost lead | Medium |
| Qualified lead | Medium |
| Active opportunity | Medium, unless in Negotiation |
| Converted pending order | Medium |
| MQL | Medium |
| New lead | Low |
| Dormant lead | Low |
| Active customer | Low |

## 6. Fixed Reference Date

The pipeline uses November 16, 2026, rather than the system date.

This ensures that lifecycle classification, activity scoring and renewal calculations produce reproducible results.