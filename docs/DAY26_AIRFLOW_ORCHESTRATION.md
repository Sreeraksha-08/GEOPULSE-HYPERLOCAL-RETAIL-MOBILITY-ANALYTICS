# Day 26 – Airflow Validation Pipeline

## Objective

Implement and manually execute an Apache Airflow DAG to orchestrate read-only validation of GeoPulse input datasets followed by automated FastAPI test execution.

## Environment

- Apache Airflow: 3.4.0
- Python: 3.14.4
- Dedicated environment: `.venv-geopulse-airflow`
- DAG ID: `geopulse_validation_pipeline`
- Execution date: 5 December 2026
- Trigger type: Manual DAG test
- Schedule: None (`schedule=None`)

## Pipeline Tasks

### 1. validate_input_data

Validates the existing simulated project datasets without regenerating or overwriting them.

Verified output:
- Movement records: 336,000
- Stores: 16
- Zones: 25

Result: SUCCESS

### 2. run_api_tests

Runs the existing API test suite using the project's API virtual environment.

Verified output:
- Tests passed: 19
- Tests failed: 0
- Execution time: 17.30 seconds
- Process exit code: 0

Result: SUCCESS

One Starlette/httpx deprecation warning was reported. It did not affect the test result.

## DAG Execution Result

Command: `airflow dags test geopulse_validation_pipeline 2026-12-05`

Verified outcome:
- DAG discovered and registered successfully.
- DAG import errors: None reported.
- Both expected tasks were listed.
- Both tasks completed successfully.
- Overall DAG run state: SUCCESS
- Approximate total execution time: 49 seconds.

## Scope and Limitations

This DAG currently validates existing local simulated datasets and runs the FastAPI tests. It does not execute the simulator, Spark/Sedona, Snowflake, or dbt workflows.

Snowflake/dbt runtime execution remains separate because of the previously encountered authentication issue. No dbt runtime success is claimed here.

The DAG is manually triggered and is not configured as a production scheduled pipeline.

## Privacy

All mobility data used by GeoPulse is simulated. No real individual location data is used.

## Day 26 Outcome

Implemented and successfully executed a two-task Airflow validation pipeline. The run verified the expected input dataset counts and automatically executed all 19 existing API tests successfully.
