import pandas as pd

from src.lifecycle import classify_lifecycle


def create_test_data():

    leads = pd.DataFrame([
        {
            "lead_id": "L001",
            "lead_status": "Qualified",
            "company_size": 100,
            "created_date": "2026-10-01"
        },
        {
            "lead_id": "L002",
            "lead_status": "Converted",
            "company_size": 100,
            "created_date": "2026-10-01"
        },
        {
            "lead_id": "L003",
            "lead_status": "New",
            "company_size": 100,
            "created_date": "2026-11-01"
        }
    ])

    opportunities = pd.DataFrame([
        {
            "lead_id": "L001",
            "stage": "Negotiation"
        }
    ])

    orders = pd.DataFrame([
        {
            "lead_id": "L002",
            "order_id": "O001",
            "order_date": "2026-11-01",
            "contract_end_date": "2027-01-15"
        }
    ])

    tickets = pd.DataFrame([
        {
            "lead_id": "L002",
            "ticket_id": "T001",
            "status": "Open",
            "severity": "High"
        }
    ])

    scores = pd.DataFrame([
        {"lead_id": "L001", "lead_score": 25},
        {"lead_id": "L002", "lead_score": 10},
        {"lead_id": "L003", "lead_score": 25}
    ])

    return leads, opportunities, orders, tickets, scores


def test_negotiation_routes_to_sales_with_high_priority():

    leads, opportunities, orders, tickets, scores = create_test_data()

    result = classify_lifecycle(
        leads, opportunities, orders, tickets, scores
    )

    lead = result[result["lead_id"] == "L001"].iloc[0]

    assert lead["lifecycle_stage"] == "Opportunity"
    assert lead["assigned_team"] == "Inside Sales"
    assert lead["priority"] == "High"


def test_high_severity_ticket_routes_to_service():

    leads, opportunities, orders, tickets, scores = create_test_data()

    result = classify_lifecycle(
        leads, opportunities, orders, tickets, scores
    )

    lead = result[result["lead_id"] == "L002"].iloc[0]

    assert lead["assigned_team"] == "Service"
    assert lead["priority"] == "High"


def test_mql_threshold_classification():

    leads, opportunities, orders, tickets, scores = create_test_data()

    result = classify_lifecycle(
        leads, opportunities, orders, tickets, scores
    )

    lead = result[result["lead_id"] == "L003"].iloc[0]

    assert lead["lifecycle_stage"] == "MQL"
    assert lead["assigned_team"] == "Marketing Nurture"


def test_every_lead_has_one_assignment():

    leads, opportunities, orders, tickets, scores = create_test_data()

    result = classify_lifecycle(
        leads, opportunities, orders, tickets, scores
    )

    assert len(result) == len(leads)
    assert result["lead_id"].nunique() == len(leads)
    assert result["lifecycle_stage"].notna().all()
    assert result["assigned_team"].notna().all()
    assert result["priority"].notna().all()