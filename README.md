# Furnishka CRM Lifecycle ETL Pipeline

## Project Overview

This project implements a CRM Lifecycle ETL pipeline that extracts, cleans, transforms and classifies CRM data.

The pipeline assigns leads to lifecycle stages, calculates lead scores, determines team ownership and generates team-specific work queues.

It also loads transformed data into a SQLite database and provides SQL analytics for business reporting.

## Technology Stack

- Python 3
- Pandas
- SQLite
- SQL
- Pytest

## Project Structure

```text
crm_lifecycle_etl/
│
├── data/
│   └── raw/
│
├── docs/
│   ├── lifecycle_design.md
│   └── decisions.md
│
├── output/
│   ├── rejects/
│   ├── team_queues/
│   └── crm_lifecycle.db
│
├── sql/
│   └── analytics.sql
│
├── src/
│   ├── extract.py
│   ├── transform.py
│   ├── cleaning.py
│   ├── scoring.py
│   ├── lifecycle.py
│   ├── database.py
│   ├── queues.py
│   ├── run_pipeline.py
│   └── run_analytics.py
│
├── tests/
│   ├── test_cleaning.py
│   └── test_lifecycle.py
│
└── README.md
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install pandas pytest
```

## Run the ETL Pipeline

```bash
python -m src.run_pipeline
```

The pipeline performs:

1. Data extraction.
2. Data cleaning and transformation.
3. Duplicate detection and handling.
4. Invalid-record quarantine.
5. Lead scoring.
6. Lifecycle classification.
7. Team assignment.
8. SQLite database creation.
9. Team-specific CSV work-queue generation.
10. Pipeline validation.

## Run SQL Analytics

```bash
python -m src.run_analytics
```

Five analytical queries are included:

1. Leads by lifecycle stage.
2. Team workload by priority.
3. Customer value in the renewal window.
4. Lead source conversion performance.
5. High-severity open tickets ranked by customer value.

## Run Automated Tests

```bash
python -m pytest -v
```

The test suite validates data cleaning and lifecycle-routing rules.

## Output Files

- `output/crm_lifecycle.db`: SQLite warehouse.
- `output/rejects/rejected_records.csv`: Rejected records and reasons.
- `output/team_queues/`: Separate CSV work queues for each assigned team.

## Reproducibility

The pipeline uses November 16, 2026, as its fixed reference date.

Running the pipeline again overwrites the generated database and queue outputs rather than appending duplicate results.

## Business Assumptions

Refer to:

- `docs/lifecycle_design.md`
- `docs/decisions.md`

These documents describe lifecycle definitions, routing precedence, scoring rules and business assumptions.
## Production Operations

Production scheduling, bad-run detection, recovery, monitoring and lifecycle rule versioning are documented in docs/operations.md.

## Analytics Results

The output of all five SQL analytics queries is saved in sql/analytics_results.txt.

## Automated Test Results

Run python -m pytest -v to execute the automated tests covering data cleaning and lifecycle routing.
The current test suite contains 10 passing tests.
