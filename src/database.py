import sqlite3
from pathlib import Path


DB_PATH = Path("output/crm_lifecycle.db")


def create_database(cleaned_data, final_leads):

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    try:
        conn.execute("PRAGMA foreign_keys = ON")

        cursor = conn.cursor()

        # Drop existing tables so each run starts fresh
        cursor.executescript("""
            DROP TABLE IF EXISTS lead_classification;
            DROP TABLE IF EXISTS tickets;
            DROP TABLE IF EXISTS orders;
            DROP TABLE IF EXISTS opportunities;
            DROP TABLE IF EXISTS activities;
            DROP TABLE IF EXISTS leads;
        """)

        # 1. Leads table
        cursor.execute("""
            CREATE TABLE leads (
                lead_id TEXT PRIMARY KEY,
                first_name TEXT,
                last_name TEXT,
                email TEXT,
                phone TEXT,
                company TEXT,
                company_size TEXT,
                industry TEXT,
                country TEXT,
                source TEXT,
                lead_status TEXT,
                created_date TEXT,
                owner TEXT
            )
        """)

        # 2. Activities table
        cursor.execute("""
            CREATE TABLE activities (
                activity_id TEXT PRIMARY KEY,
                lead_id TEXT NOT NULL,
                activity_type TEXT,
                activity_date TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
            )
        """)

        # 3. Opportunities table
        cursor.execute("""
            CREATE TABLE opportunities (
                opp_id TEXT PRIMARY KEY,
                lead_id TEXT NOT NULL,
                stage TEXT,
                amount REAL,
                close_date TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
            )
        """)

        # 4. Orders table
        cursor.execute("""
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY,
                lead_id TEXT NOT NULL,
                order_date TEXT,
                amount REAL,
                contract_end_date TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
            )
        """)

        # 5. Tickets table
        cursor.execute("""
            CREATE TABLE tickets (
                ticket_id TEXT PRIMARY KEY,
                lead_id TEXT NOT NULL,
                opened_date TEXT,
                status TEXT,
                severity TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
            )
        """)

        # 6. Final lead classification table
        cursor.execute("""
            CREATE TABLE lead_classification (
                lead_id TEXT PRIMARY KEY,
                lead_score REAL,
                lifecycle_stage TEXT NOT NULL,
                assigned_team TEXT NOT NULL,
                priority TEXT NOT NULL,
                classification_reason TEXT,
                FOREIGN KEY (lead_id) REFERENCES leads(lead_id)
            )
        """)

        conn.commit()

        # Insert cleaned datasets
        for table_name, dataframe in cleaned_data.items():
            dataframe.to_sql(
                table_name,
                conn,
                if_exists="append",
                index=False
            )

        # Insert final classifications
        classification_columns = [
            "lead_id",
            "lead_score",
            "lifecycle_stage",
            "assigned_team",
            "priority",
            "classification_reason"
        ]

        final_leads[classification_columns].to_sql(
            "lead_classification",
            conn,
            if_exists="append",
            index=False
        )

        # Helpful indexes for queries
        cursor.execute("""
            CREATE INDEX idx_classification_team
            ON lead_classification(assigned_team)
        """)

        cursor.execute("""
            CREATE INDEX idx_classification_stage
            ON lead_classification(lifecycle_stage)
        """)

        conn.commit()

        print("\n========== DATABASE VALIDATION ==========")

        tables = [
            "leads",
            "activities",
            "opportunities",
            "orders",
            "tickets",
            "lead_classification"
        ]

        for table in tables:
            count = cursor.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            print(f"{table}: {count} records")

        print(f"\nDatabase created successfully: {DB_PATH}")

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()