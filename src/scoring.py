import logging
import pandas as pd

ACTIVITY_WEIGHTS = {
    "web_visit": 1,
    "email_open": 2,
    "form_submit": 5,
    "call": 5,
    "meeting": 8,
    "demo_request": 10
}


def calculate_lead_scores(leads, activities, as_of_date="2026-11-16"):
    """
    Calculate an engagement score for every lead.

    Activities after as_of_date are excluded.
    Leads without activities receive a score of zero.
    """

    acts = activities.copy()

    # Convert activity dates into datetime values
    acts["activity_date"] = pd.to_datetime(
        acts["activity_date"],
        errors="coerce"
    )

    cutoff_date = pd.Timestamp(as_of_date)

    # Exclude invalid and future activity dates
    acts = acts[
        acts["activity_date"].notna()
        & (acts["activity_date"] <= cutoff_date)
    ].copy()

    # Identify activity types without defined weights
    unknown_types = set(acts["activity_type"]) - set(ACTIVITY_WEIGHTS)

    if unknown_types:
        logging.warning("Unknown activity types: %s", unknown_types)

    # Assign points to activities
    acts["points"] = acts["activity_type"].map(
        ACTIVITY_WEIGHTS
    ).fillna(0)

    # Calculate total score per lead
    scores = (
        acts.groupby("lead_id")["points"]
        .sum()
        .reset_index()
        .rename(columns={"points": "lead_score"})
    )

    # Include every lead, even those with no activities
    result = leads[["lead_id"]].merge(
        scores,
        on="lead_id",
        how="left"
    )

    result["lead_score"] = result["lead_score"].fillna(0).astype(int)

    return result