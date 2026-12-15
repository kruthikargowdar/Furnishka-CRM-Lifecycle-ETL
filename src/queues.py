import logging
import re
from pathlib import Path


OUTPUT_DIR = Path("output") / "team_queues"


def generate_team_queues(final_leads):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    team_count = 0

    for team, team_leads in final_leads.groupby("assigned_team"):

        # Convert team name into a safe filename
        filename = re.sub(
            r"[^a-z0-9]+",
            "_",
            team.lower()
        ).strip("_")

        output_path = OUTPUT_DIR / f"{filename}.csv"

        # Save team-specific leads
        team_leads.to_csv(output_path, index=False)

        team_count += 1

        logging.info(
            "Generated queue for %s: %d leads",
            team,
            len(team_leads)
        )

    logging.info(
        "Successfully generated %d team queues in %s",
        team_count,
        OUTPUT_DIR
    )