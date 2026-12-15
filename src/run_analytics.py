import sqlite3
from pathlib import Path


DB_PATH = "output/crm_lifecycle.db"
SQL_PATH = Path("sql/analytics.sql")


def main():

    connection = sqlite3.connect(DB_PATH)

    sql_content = SQL_PATH.read_text(encoding="utf-8")

    queries = [
        query.strip()
        for query in sql_content.split(";")
        if query.strip()
    ]

    for index, query in enumerate(queries, start=1):

        print(f"\n{'=' * 60}")
        print(f"QUERY {index} RESULTS")
        print("=" * 60)

        cursor = connection.execute(query)

        columns = [description[0] for description in cursor.description]

        print(" | ".join(columns))
        print("-" * 60)

        rows = cursor.fetchall()

        for row in rows:
            print(" | ".join(str(value) for value in row))

        print(f"\nTotal rows: {len(rows)}")

    connection.close()


if __name__ == "__main__":
    main()