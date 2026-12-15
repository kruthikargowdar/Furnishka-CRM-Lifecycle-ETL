from src.extract import extract_data
from src.transform import transform_data
from src.scoring import calculate_lead_scores


AS_OF_DATE = "2026-11-16"


def main():
    # Extract source data
    datasets = extract_data()

    # Clean and transform data
    cleaned_data, id_map, rejects = transform_data(datasets)

    # Calculate lead scores
    scores = calculate_lead_scores(
        cleaned_data["leads"],
        cleaned_data["activities"],
        AS_OF_DATE
    )

    print("\n--- LEAD SCORE SUMMARY ---")
    print(scores["lead_score"].describe())

    print("\n--- SCORE DISTRIBUTION ---")

    print("Score 0:", (scores["lead_score"] == 0).sum())
    print("Score 1-10:", scores["lead_score"].between(1, 10).sum())
    print("Score 11-20:", scores["lead_score"].between(11, 20).sum())
    print("Score 21-30:", scores["lead_score"].between(21, 30).sum())
    print("Score above 30:", (scores["lead_score"] > 30).sum())

    print("\n--- TOP 10 ENGAGED LEADS ---")
    print(
        scores.sort_values(
            "lead_score",
            ascending=False
        ).head(10).to_string(index=False)
    )

    print("\n--- MQL THRESHOLD COMPARISON ---")

    for threshold in [15, 20, 25]:
        count = (scores["lead_score"] >= threshold).sum()
        percentage = (count / len(scores)) * 100

        print(
            f"Threshold >= {threshold}: "
            f"{count} leads ({percentage:.1f}%)"
        )

if __name__ == "__main__":
    main()
