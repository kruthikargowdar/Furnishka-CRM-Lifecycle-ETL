import logging

from src.extract import extract_data
from src.transform import transform_data
from src.scoring import calculate_lead_scores
from src.lifecycle import classify_lifecycle
from src.database import create_database
from src.queues import generate_team_queues

AS_OF_DATE = "2026-11-16"
MQL_THRESHOLD = 20


def main():

    # ----------------------------------
    # 1. EXTRACT DATA
    # ----------------------------------

    logging.info("Starting CRM Lifecycle ETL Pipeline")

    datasets = extract_data()

    # ----------------------------------
    # 2. TRANSFORM DATA
    # ----------------------------------

    cleaned_data, id_map, rejects = transform_data(datasets)

    logging.info("Data transformation completed")

    # ----------------------------------
    # 3. CALCULATE LEAD SCORES
    # ----------------------------------

    scores = calculate_lead_scores(
        cleaned_data["leads"],
        cleaned_data["activities"],
        AS_OF_DATE
    )

    logging.info("Lead scoring completed")

    # ----------------------------------
    # 4. CLASSIFY LIFECYCLE
    # ----------------------------------

    final_leads = classify_lifecycle(
        leads=cleaned_data["leads"],
        opportunities=cleaned_data["opportunities"],
        orders=cleaned_data["orders"],
        tickets=cleaned_data["tickets"],
        scores=scores,
        mql_threshold=MQL_THRESHOLD,
        as_of_date=AS_OF_DATE
    )
    # Load transformed data and classifications into SQLite
    create_database(cleaned_data, final_leads)
    
    logging.info("Lifecycle classification completed")
    # Generate separate CSV work queues for each team
    generate_team_queues(final_leads)

    # ----------------------------------
    # 5. DISPLAY LIFECYCLE SUMMARY
    # ----------------------------------

    print("\n========== LIFECYCLE DISTRIBUTION ==========")

    print(
        final_leads["lifecycle_stage"]
        .value_counts()
        .to_string()
    )

    # ----------------------------------
    # 6. DISPLAY TEAM DISTRIBUTION
    # ----------------------------------

    print("\n========== TEAM DISTRIBUTION ==========")

    print(
        final_leads["assigned_team"]
        .value_counts()
        .to_string()
    )

    # ----------------------------------
    # 7. DISPLAY PRIORITY DISTRIBUTION
    # ----------------------------------

    print("\n========== PRIORITY DISTRIBUTION ==========")

    print(
        final_leads["priority"]
        .value_counts()
        .to_string()
    )

    # ----------------------------------
    # 8. DISPLAY Service OVERRIDES
    # ----------------------------------

    service_leads = final_leads[
        final_leads["assigned_team"] == "Service"
    ]

    print("\n==========SERVICE ROUTING ==========")

    print("Service-routed leads:", len(service_leads))

    # ----------------------------------
    # 9. DISPLAY FINAL SAMPLE
    # ----------------------------------

    print("\n========== FINAL LEAD CLASSIFICATION ==========")

    columns = [
        "lead_id",
        "lead_status",
        "lead_score",
        "lifecycle_stage",
        "assigned_team",
        "priority",
        "classification_reason"
    ]

    print(
        final_leads[columns]
        .head(15)
        .to_string(index=False)
    )

    # ----------------------------------
    # 10. VALIDATION
    # ----------------------------------

    print("\n========== PIPELINE VALIDATION ==========")

    print("Total classified leads:", len(final_leads))

    print(
        "Unique lead IDs:",
        final_leads["lead_id"].nunique()
    )

    print(
        "Missing lifecycle stages:",
        final_leads["lifecycle_stage"].isna().sum()
    )

    print(
        "Missing team assignments:",
        final_leads["assigned_team"].isna().sum()
    )

    print(
        "Missing priorities:",
        final_leads["priority"].isna().sum()
    )

    print(
        "Rejected records:",
        len(rejects)
    )

    print("\nETL PIPELINE EXECUTION COMPLETED!")


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s: %(message)s"
    )

    main()