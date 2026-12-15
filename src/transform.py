import json
import logging
from pathlib import Path

import pandas as pd

from src.cleaning import (
    clean_email,
    clean_phone,
    clean_date,
    clean_amount,
    clean_country,
    clean_status
)

TODAY = "2026-11-16"

CHILD_TABLES = [
    "activities",
    "opportunities",
    "orders",
    "tickets"
]

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)


def make_reject(table, row, reason, record_id_column):
    return {
        "source_table": table,
        "record_id": row.get(record_id_column, ""),
        "lead_id": row.get("lead_id", ""),
        "reason": reason,
        "raw_record": json.dumps(row.to_dict(), default=str)
    }


def transform_data(datasets):
    data = {
        name: df.copy()
        for name, df in datasets.items()
    }

    rejects = []

    # ----------------------------------
    # 1. REMOVE EXACT DUPLICATE ACTIVITIES
    # ----------------------------------

    activities = data["activities"]

    duplicate_mask = activities.duplicated(keep="first")

    for _, row in activities[duplicate_mask].iterrows():
        rejects.append(
            make_reject(
                "activities",
                row,
                "EXACT_DUPLICATE_ACTIVITY",
                "activity_id"
            )
        )

    data["activities"] = activities.drop_duplicates().copy()

    logging.info(
        "Removed %d exact duplicate activities",
        duplicate_mask.sum()
    )

    # ----------------------------------
    # 2. NORMALIZE LEAD EMAILS
    # ----------------------------------

    leads = data["leads"].copy()

    leads["email"] = leads["email"].apply(clean_email)

    leads["created_date"] = leads["created_date"].apply(clean_date)

    leads["phone"] = leads["phone"].apply(clean_phone)

    leads["country"] = leads["country"].apply(clean_country)

    leads["lead_status"] = leads["lead_status"].apply(clean_status)

    # ----------------------------------
    # 3. DEDUPLICATE LEADS
    # ----------------------------------

    id_map = {}

    leads_with_email = leads[leads["email"].notna()]

    for email, group in leads_with_email.groupby("email"):

        if len(group) == 1:
            continue

        # Earliest-created record becomes canonical.
        # lead_id provides deterministic tie-breaking.
        group = group.sort_values(
            ["created_date", "lead_id"]
        )

        canonical = group.iloc[0].copy()
        canonical_id = canonical["lead_id"]

        duplicates = group.iloc[1:]

        for _, duplicate in duplicates.iterrows():

            duplicate_id = duplicate["lead_id"]

            id_map[duplicate_id] = canonical_id

            # Fill blank canonical fields from duplicate.
            for column in leads.columns:

                current = canonical[column]
                incoming = duplicate[column]

                if (
                    pd.isna(current)
                    or str(current).strip() == ""
                ) and not (
                    pd.isna(incoming)
                    or str(incoming).strip() == ""
                ):
                    canonical[column] = incoming

        # Update canonical record
        leads.loc[
            leads["lead_id"] == canonical_id,
            leads.columns
        ] = canonical.values

    # Remap duplicate lead IDs in every child table.
    for table in CHILD_TABLES:

        data[table]["lead_id"] = (
            data[table]["lead_id"]
            .replace(id_map)
        )

    leads = leads[
        ~leads["lead_id"].isin(id_map.keys())
    ].copy()

    data["leads"] = leads

    logging.info(
        "Merged %d duplicate leads",
        len(id_map)
    )

    # ----------------------------------
    # 4. NORMALIZE CHILD TABLES
    # ----------------------------------

    date_columns = {
        "activities": ["activity_date"],
        "opportunities": ["close_date"],
        "orders": [
            "order_date",
            "contract_end_date"
        ],
        "tickets": ["opened_date"]
    }

    amount_columns = {
        "opportunities": ["amount"],
        "orders": ["amount"]
    }

    for table in CHILD_TABLES:

        df = data[table].copy()

        # Normalize dates
        for column in date_columns[table]:
            df[column] = df[column].apply(clean_date)

        # Normalize amounts
        for column in amount_columns.get(table, []):
            df[column] = df[column].apply(clean_amount)

        data[table] = df

    # ----------------------------------
    # 5. QUARANTINE ORPHAN CHILD RECORDS
    # ----------------------------------

    valid_lead_ids = set(data["leads"]["lead_id"])

    id_columns = {
        "activities": "activity_id",
        "opportunities": "opp_id",
        "orders": "order_id",
        "tickets": "ticket_id"
    }

    for table in CHILD_TABLES:

        df = data[table]

        orphan_mask = ~df["lead_id"].isin(valid_lead_ids)

        for _, row in df[orphan_mask].iterrows():

            rejects.append(
                make_reject(
                    table,
                    row,
                    "ORPHAN_LEAD_REFERENCE",
                    id_columns[table]
                )
            )

        data[table] = df[~orphan_mask].copy()

        logging.info(
            "%s: quarantined %d orphan records",
            table,
            orphan_mask.sum()
        )

    # ----------------------------------
    # 6. LOG FINAL ROW COUNTS
    # ----------------------------------

    for table, df in data.items():

        logging.info(
            "%s: %d rows after transformation",
            table,
            len(df)
        )

    return data, id_map, pd.DataFrame(rejects)
