# GeoPulse — Hyperlocal Retail Mobility Analytics
## Final Project Report

**Project Duration:** 10 November 2026 – 10 December 2026  
**Project Type:** Simulated geospatial and retail mobility analytics  
**Data Privacy:** Simulated data only; no real individual location tracking.

---

## 1. Introduction

GeoPulse is a hyperlocal retail mobility analytics project. It studies simulated movement patterns across different areas of Bengaluru to understand activity in residential, office and retail zones.

The project uses data processing, geospatial analysis and visualization to explore how movement patterns and store catchment areas can support retail location analysis.

## 2. Project Objectives

- Create a simulated city environment with geographical zones and store locations.
- Generate simulated device movement data.
- Store and process mobility data.
- Match movement records with geographical zones.
- Analyze store catchment areas using spatial operations.
- Prepare analytical models for footfall summaries.
- Build an API and dashboard to present project results.
- Validate data and application components through automated tests and workflow orchestration.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data generation, processing and validation |
| Snowflake | Raw mobility data storage |
| Apache Spark | Large-scale data processing |
| Apache Sedona | Geospatial operations |
| dbt | Analytics model configuration and transformation |
| FastAPI | Backend API development |
| React | Frontend dashboard |
| Apache Airflow | Workflow orchestration and validation |
| Git and GitHub | Version control and project documentation |

## 4. Project Implementation

### 4.1 City and Data Simulation

- Created a simulated Bengaluru study area measuring 10 km × 10 km.
- Divided the study area into 25 zones.
- Defined 9 residential zones, 9 office zones and 7 retail zones.
- Created 16 store locations: 12 existing and 4 candidate stores.
- Simulated movement for 1,000 devices over 7 days.
- Generated 336,000 movement records.

### 4.2 Data Storage and Processing

- Prepared the simulated mobility dataset.
- Loaded raw movement data into the Snowflake raw table.
- Used Apache Spark to process movement records.
- Used Apache Sedona for spatial operations.

### 4.3 Spatial Analysis

- Matched movement points with geographical zone polygons.
- Matched all 336,000 movement records to zones, with zero unmatched records in the verified spatial run.
- Performed 500-metre store catchment proximity analysis for 16 stores.
- Recorded 54,458 simulated movement-point proximity matches:
  - Existing stores: 41,267
  - Candidate stores: 13,191

These proximity matches indicate simulated movement points within the defined distance. They are not confirmed customer visits or actual customer counts.

### 4.4 dbt Analytics

- Configured the dbt project and Snowflake profile.
- Defined hourly and morning/evening footfall analytics models.
- Verified project parsing and model/test discovery.
- Full dbt warehouse execution and runtime tests remain unverified because of a Snowflake authentication issue.

### 4.5 FastAPI Backend

Developed API endpoints for accessing project information and analytics:

- `/`
- `/health`
- `/stores`
- `/zones`
- `/footfall`
- `/store-analytics`
- `/analytics-summary`

The API provides structured project data that can be consumed by the frontend dashboard.

### 4.6 React Dashboard

Developed a React dashboard that connects to the FastAPI backend.

The dashboard includes:
- Analytics summary cards.
- Activity information.
- Zone overview.
- Store portfolio information.
- Data refresh and error handling.

The frontend-to-API integration was verified through the Vite development server proxy.

### 4.7 Apache Airflow

Created the `geopulse_validation_pipeline` DAG with two tasks:

- `validate_input_data`: checks movement, store and zone input data.
- `run_api_tests`: executes the API automated tests.

A manual Airflow DAG test completed successfully. Input validation confirmed 336,000 movement records, 16 stores and 25 zones. The API task reported 19 passing tests.

## 5. Final Testing and Evaluation

The Day 29 automated test execution produced the following results:

| Test Group | Tests Passed |
|---|---:|
| City geography | 5 |
| Spark and Sedona setup | 3 |
| Movement data | 9 |
| FastAPI | 19 |
| **Total** | **36** |

The test runs displayed non-failing deprecation warnings from Spark and Starlette/httpx. All 36 tests passed.

The Airflow validation pipeline was also tested separately, and both tasks completed successfully.


### Additional Airflow Verification — 9 December 2026

The Airflow DAG `geopulse_validation_pipeline` was manually tested again.
The validation task completed successfully and confirmed 336,000 movement
records, 16 stores, 25 zones, and references to all 25 movement zones.
The API test task completed with 19 tests passed and one warning.
The overall DAG test run finished successfully.

## 6. Key Project Results

| Metric | Verified Result |
|---|---:|
| Simulated study area | 10 km × 10 km |
| Geographical zones | 25 |
| Store locations | 16 |
| Simulated devices | 1,000 |
| Simulation duration | 7 days |
| Movement records | 336,000 |
| Zone-matched movement records | 336,000 |
| Unmatched records in spatial run | 0 |
| Store catchment proximity matches | 54,458 |
| Automated tests passed | 36 |

## 7. Limitations

- The project uses simulated mobility data and does not represent actual customer behaviour.
- Store catchment proximity matches should not be interpreted as confirmed store visits.
- Full dbt model execution and warehouse tests could not be verified because Snowflake authentication was blocked.
- Therefore, the report distinguishes verified processing and application results from configured but unverified warehouse execution.

## 8. Future Improvements

- Resolve Snowflake authentication and complete dbt runtime validation.
- Add more advanced retail performance metrics.
- Improve interactive geographical visualization.
- Extend the analysis with additional simulated time periods and scenarios.
- Evaluate candidate store locations using additional business factors.

## 9. Conclusion

GeoPulse demonstrates a workflow for generating simulated mobility data, processing geographical information, analyzing store catchment areas and presenting analytics through an API and dashboard.

The project combines Python, Spark, Sedona, Snowflake, dbt, FastAPI, React and Airflow. The verified results include 336,000 movement records, 25 geographical zones, 16 store locations and 36 passing automated tests.

The project provides a foundation for exploring how simulated mobility patterns can support hyperlocal retail location analysis.

## 10. Data Privacy Statement

All mobility records in GeoPulse are simulated for learning, analysis and demonstration. The project does not track real individuals or use real personal location information.
