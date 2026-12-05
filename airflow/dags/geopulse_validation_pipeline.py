import csv
import json
import os
import subprocess
from pathlib import Path

import pendulum
from airflow.sdk import dag, task


PROJECT_ROOT = Path(__file__).resolve().parents[2]
API_DIR = PROJECT_ROOT / "api"
API_PYTHON = API_DIR / ".venv" / "bin" / "python"


@dag(
    dag_id="geopulse_validation_pipeline",
    description="Validate GeoPulse input data and run API tests",
    start_date=pendulum.datetime(2026, 12, 5, tz="UTC"),
    schedule=None,
    catchup=False,
    tags=["geopulse", "validation"],
)
def geopulse_validation_pipeline():

    @task
    def validate_input_data():
        movement_file = PROJECT_ROOT / "sample_data/device_movement_day4.csv"
        stores_file = PROJECT_ROOT / "sample_data/bengaluru_stores.csv"
        zones_file = PROJECT_ROOT / "sample_data/bengaluru_zones.geojson"

        for path in [movement_file, stores_file, zones_file, API_PYTHON]:
            if not path.exists():
                raise FileNotFoundError(f"Required file not found: {path}")

        def count_csv_rows(path):
            with path.open(newline="", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                if not reader.fieldnames:
                    raise ValueError(f"CSV has no header: {path}")
                count = sum(1 for _ in reader)
                return count

        movement_count = count_csv_rows(movement_file)
        store_count = count_csv_rows(stores_file)

        zones_data = json.loads(zones_file.read_text(encoding="utf-8"))
        if zones_data.get("type") != "FeatureCollection":
            raise ValueError("Zones GeoJSON is not a FeatureCollection")

        zone_count = len(zones_data.get("features", []))

        expected = {
            "movement_records": 336000,
            "stores": 16,
            "zones": 25,
        }
        actual = {
            "movement_records": movement_count,
            "stores": store_count,
            "zones": zone_count,
        }

        if actual != expected:
            raise ValueError(
                f"Unexpected project data counts. "
                f"Expected {expected}; found {actual}"
            )

        print("GeoPulse input-data validation passed.")
        print(actual)
        return actual

    @task
    def run_api_tests():
        if not API_PYTHON.exists():
            raise FileNotFoundError(f"API Python environment not found: {API_PYTHON}")

        result = subprocess.run(
            [str(API_PYTHON), "-m", "pytest", "test_api.py", "-q"],
            cwd=str(API_DIR),
            check=True,
            env=os.environ.copy(),
        )

        print(f"API test command completed with exit code {result.returncode}")
        return "API tests completed successfully"

    data_validation = validate_input_data()
    api_validation = run_api_tests()

    data_validation >> api_validation


geopulse_validation_pipeline()
