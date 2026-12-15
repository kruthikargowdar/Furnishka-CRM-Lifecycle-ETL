# Production Operations

## 1. Nightly Pipeline Execution

The ETL pipeline is designed to run once every night using Windows Task Scheduler or a Linux cron job.

Execution command:

python -m src.run_pipeline

The pipeline extracts the latest CRM data, cleans and transforms records, calculates lead scores, assigns lifecycle stages and teams, and refreshes the warehouse and team queues.

## 2. Bad-Run Detection

A production run should be flagged as failed if:

- Any required input file is missing.
- Required columns are missing.
- Database loading fails.
- Duplicate lead classifications are generated.
- A lead is missing its lifecycle stage, assigned team or priority.
- Rejected records exceed an agreed threshold.

Row counts should be logged at every pipeline stage and compared with previous successful runs to identify unexpected changes.

## 3. Idempotency and Recovery

The current pipeline recreates its generated database and team queue outputs instead of appending duplicate records on repeated runs.

For production, failed runs should generate an alert, preserve diagnostic logs and allow the pipeline to be rerun after correcting the issue.

## 4. Lifecycle Rule Changes

Lifecycle rules should be maintained separately from historical output.

For production, each rule change should have a version number and effective date. Each pipeline run should record the rule version used.

Historical classifications should remain available for auditing rather than being silently overwritten when business rules change.

## 5. Monitoring

Monitor:

- Extracted, transformed and rejected record counts.
- Lifecycle-stage distribution.
- Team workload and priority distribution.
- Pipeline execution status and duration.
- Unexpected changes in data volume.
