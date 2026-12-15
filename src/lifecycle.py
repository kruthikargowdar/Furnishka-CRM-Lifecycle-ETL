import pandas as pd


AS_OF_DATE = "2026-11-16"
MQL_THRESHOLD = 20
RENEWAL_WINDOW_DAYS = 90
ONBOARDING_WINDOW_DAYS = 30
ENTERPRISE_SIZE_THRESHOLD = 500

ACTIVE_OPPORTUNITY_STAGES = [
    "Qualification",
    "Proposal",
    "Negotiation"
]

OPEN_TICKET_STATUSES = [
    "Open",
    "Pending",
    "Escalated"
]


def classify_lifecycle(
    leads,
    opportunities,
    orders,
    tickets,
    scores,
    mql_threshold=MQL_THRESHOLD,
    as_of_date=AS_OF_DATE
):

    result = leads.copy()
    reference_date = pd.Timestamp(as_of_date)

    # 1. PREPARE SCORES
    result = result.merge(
        scores[["lead_id", "lead_score"]],
        on="lead_id",
        how="left"
    )

    result["lead_score"] = result["lead_score"].fillna(0)

    # 2. PREPARE ORDER DATA
    valid_orders = orders.copy()

    valid_orders["order_date"] = pd.to_datetime(
        valid_orders["order_date"], errors="coerce"
    )

    valid_orders["contract_end_date"] = pd.to_datetime(
        valid_orders["contract_end_date"], errors="coerce"
    )

    valid_orders = valid_orders[
        valid_orders["order_id"].notna()
        & valid_orders["order_date"].notna()
        & (valid_orders["order_date"] <= reference_date)
    ]

    customer_orders = {
        lead_id: group
        for lead_id, group in valid_orders.groupby("lead_id")
    }

    # 3. ACTIVE OPPORTUNITIES
    active_opportunities = opportunities[
        opportunities["stage"].astype(str).str.strip().str.lower().isin(
            [s.lower() for s in ACTIVE_OPPORTUNITY_STAGES]
        )
    ]

    opportunity_ids = set(active_opportunities["lead_id"])

    negotiation_ids = set(
        active_opportunities[
            active_opportunities["stage"].astype(str).str.strip().str.lower()
            == "negotiation"
        ]["lead_id"]
    )

    # 4. HIGH-SEVERITY OPEN TICKETS
    open_tickets = tickets[
        tickets["status"].astype(str).str.strip().str.lower().isin(
            [s.lower() for s in OPEN_TICKET_STATUSES]
        )
        & (
            tickets["severity"].astype(str).str.strip().str.lower()
            == "high"
        )
    ]

    support_ids = set(open_tickets["lead_id"])

    # 5. CLASSIFICATION
    lifecycle = []
    assigned_teams = []
    priorities = []
    reasons = []

    for _, lead in result.iterrows():

        lead_id = lead["lead_id"]
        status = str(lead["lead_status"]).strip().lower()
        score = lead["lead_score"]

        company_size = pd.to_numeric(
            pd.Series([lead.get("company_size")]),
            errors="coerce"
        ).iloc[0]

        is_enterprise = (
            pd.notna(company_size)
            and company_size >= ENTERPRISE_SIZE_THRESHOLD
        )

        sales_team = (
            "Enterprise Sales"
            if is_enterprise
            else "Inside Sales"
        )

        stage = "New Lead"
        team = "Marketing Nurture"
        priority = "Low"
        reason = "New lead: no higher-priority lifecycle condition applies."

        # CUSTOMER ROUTING
        if lead_id in customer_orders:

            lead_orders = customer_orders[lead_id]

            latest_order = lead_orders["order_date"].max()
            latest_contract_end = lead_orders[
                "contract_end_date"
            ].max()

            if pd.notna(latest_contract_end):

                days_to_expiry = (
                    latest_contract_end - reference_date
                ).days

                if days_to_expiry < 0:

                    stage = "Win-back"
                    team = "Win-back"
                    priority = "High"
                    reason = "Customer contract has expired."

                elif days_to_expiry <= RENEWAL_WINDOW_DAYS:

                    stage = "Renewal Due"
                    team = "Renewals"
                    priority = "High"
                    reason = "Customer contract expires within 90 days."

                elif (
                    reference_date - latest_order
                ).days <= ONBOARDING_WINDOW_DAYS:

                    stage = "Customer Onboarding"
                    team = "Customer Success (Onboarding)"
                    priority = "Medium"
                    reason = "Recent customer purchase requires onboarding."

                else:

                    stage = "Active Customer"
                    team = "Account Management"
                    priority = "Low"
                    reason = "Existing customer with an active contract."

            elif (
                reference_date - latest_order
            ).days <= ONBOARDING_WINDOW_DAYS:

                stage = "Customer Onboarding"
                team = "Customer Success (Onboarding)"
                priority = "Medium"
                reason = "Recent customer purchase requires onboarding."

            else:

                stage = "Active Customer"
                team = "Account Management"
                priority = "Low"
                reason = "Customer has a valid order without a contract end date."

        # NON-CUSTOMER ROUTING
        elif status == "disqualified":

            stage = "Closed / Disqualified"
            team = "Reactivation"
            priority = "Low"
            reason = "Lead is disqualified and requires no active sales follow-up."

        elif status == "lost":

            stage = "Win-back"
            team = "Win-back"
            priority = "Medium"
            reason = "Previously lost lead may be considered for win-back."

        elif lead_id in opportunity_ids:

            stage = "Opportunity"
            team = sales_team
            priority = "High" if lead_id in negotiation_ids else "Medium"
            reason = "Lead has an active sales opportunity."

        elif status == "qualified":

            stage = "SQL"
            team = sales_team
            priority = "Medium"
            reason = "Lead status is Qualified."

        elif status == "converted":

            stage = "Converted - Pending Order"
            team = sales_team
            priority = "Medium"
            reason = "Lead is converted but has no valid order."

        elif score >= mql_threshold:

            stage = "MQL"
            team = "Marketing Nurture"
            priority = "Medium"
            reason = "Activity score meets the configured MQL threshold."

        else:

            created_date = pd.to_datetime(
                lead.get("created_date"),
                errors="coerce"
            )

            if (
                pd.notna(created_date)
                and (reference_date - created_date).days > 90
                and score < mql_threshold
            ):

                stage = "Dormant"
                team = "Reactivation"
                priority = "Low"
                reason = "Older lead has insufficient recent engagement."

        # NEGOTIATION PRIORITY
        if lead_id in negotiation_ids:
            priority = "High"
            reason += " Active opportunity is in Negotiation."

        # SUPPORT OVERRIDE
        if lead_id in support_ids:
            team = "Service"
            priority = "High"
            reason += " High-severity open ticket requires service attention."

        lifecycle.append(stage)
        assigned_teams.append(team)
        priorities.append(priority)
        reasons.append(reason)

    # 6. SAVE CLASSIFICATION
    result["lifecycle_stage"] = lifecycle
    result["assigned_team"] = assigned_teams
    result["priority"] = priorities
    result["classification_reason"] = reasons

    return result