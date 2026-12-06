# Day 27 — Airflow Input Data Quality Validation

**Date:** 6 December 2026  
**Project:** GeoPulse — Hyperlocal Retail Mobility Analytics  
**Environment:** Apache Airflow 3.4.0, Python 3.14.4

## 1. Objective

Strengthen the Airflow validation pipeline so that input data quality and
relationships are checked before the API test suite runs.

## 2. Input file validation

The `validate_input_data` task checks the required movement CSV, stores CSV,
and zones GeoJSON files.

### Movement data

- Checks that all required columns are present.
- Checks required values are not empty.
- Validates timestamp formatting.
- Checks allowed zone types and activity values.
- Checks latitude and longitude are numeric and within valid ranges.
- Confirms the expected 336,000 data records.
- Confirms movement zone IDs reference known GeoJSON zones.

### Store data

- Checks that all required columns are present.
- Checks required values are not empty.
- Checks store IDs are unique.
- Validates existing/candidate store types.
- Checks projected coordinates and geographic coordinates are numeric.
- Checks latitude and longitude are within valid ranges.
- Confirms the expected 16 store records.
- Confirms store zone IDs reference known GeoJSON zones.

### Zone GeoJSON

- Requires a valid GeoJSON FeatureCollection.
- Checks required feature properties.
- Checks zone IDs are present and unique.
- Validates zone types and positive area values.
- Checks Polygon geometry and coordinate-ring structure.
- Confirms the expected 25 zones.

## 3. Runtime validation results

The Airflow task completed successfully with this validation summary:

| Validation | Result |
|---|---:|
| Movement records | 336,000 |
| Store records | 16 |
| Zone features | 25 |
| Movement zones referenced | 25 |
| Unique store zones referenced | 14 |

The 14 store zones referenced are not a missing-data issue: 16 stores
share some zones, so fewer than 16 distinct zone IDs are expected.

## 4. API test execution

The second task, `run_api_tests`, executed the API test suite using the
API virtual environment.

- Tests passed: 19
- Tests failed: 0
- Runtime: 15.74 seconds
- Result: Success

One Starlette/httpx deprecation warning was reported concerning the
use of httpx with Starlette's TestClient. It did not cause a test failure.

## 5. Airflow DAG result

- DAG ID: `geopulse_validation_pipeline`
- Tasks: `validate_input_data`, `run_api_tests`
- Both tasks completed successfully.
- Overall DAG run state: `success`
- Approximate run duration: 51.21 seconds.
- Trigger type: Manual test run.
- Schedule: `None` (`schedule=None`).

## 6. Scope and limitations

This pipeline validates the available input files and runs the API tests.
It does not currently orchestrate the simulator, Spark/Sedona processing,
Snowflake loading, or dbt model execution.

Snowflake/dbt runtime execution remains pending resolution of the previously
recorded Snowflake authentication issue. This Airflow run does not establish
that dbt models or Snowflake queries executed successfully.

The DAG is manually triggered and is not a production-scheduled workflow.

## 7. Privacy

All mobility records used by this project are simulated. No real individual
location data or personal mobility information is used.

## 8. Outcome

Day 27 strengthened the Airflow pipeline with structural, value-level,
coordinate, uniqueness, and cross-reference checks before API testing.
The manual DAG test completed successfully, with 19 API tests passing.
