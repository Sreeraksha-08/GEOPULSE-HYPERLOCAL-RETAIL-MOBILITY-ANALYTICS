import csv
import json
import subprocess
from datetime import datetime
from pathlib import Path

import pendulum
from airflow.sdk import dag, task


PROJECT_ROOT = Path(__file__).resolve().parents[2]
SAMPLE_DATA = PROJECT_ROOT / "sample_data"
API_DIR = PROJECT_ROOT / "api"
API_PYTHON = API_DIR / ".venv" / "bin" / "python"

MOVEMENT_FILE = SAMPLE_DATA / "device_movement_day4.csv"
STORES_FILE = SAMPLE_DATA / "bengaluru_stores.csv"
ZONES_FILE = SAMPLE_DATA / "bengaluru_zones.geojson"

EXPECTED_MOVEMENT_ROWS = 336000
EXPECTED_STORES = 16
EXPECTED_ZONES = 25

MOVEMENT_COLUMNS = {
    "timestamp", "device_id", "zone_id", "zone_type",
    "activity", "latitude", "longitude",
}
STORE_COLUMNS = {
    "store_id", "store_type", "zone_id", "x_m",
    "y_m", "longitude", "latitude",
}
VALID_ZONE_TYPES = {"residential", "office", "retail"}
VALID_ACTIVITIES = {
    "at_home", "working", "morning_commute", "lunch_visit",
    "evening_visit", "return_home", "weekend_visit",
}
VALID_STORE_TYPES = {"existing", "candidate"}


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
        # 1. Check that all required input files and the API Python exist.
        required_paths = [
            MOVEMENT_FILE,
            STORES_FILE,
            ZONES_FILE,
            API_PYTHON,
        ]

        for path in required_paths:
            if not path.exists():
                raise FileNotFoundError(f"Required path not found: {path}")

        # 2. Validate the GeoJSON zones.
        geojson = json.loads(ZONES_FILE.read_text(encoding="utf-8"))

        if geojson.get("type") != "FeatureCollection":
            raise ValueError("Zones GeoJSON must be a FeatureCollection")

        features = geojson.get("features", [])
        zone_ids = set()

        for number, feature in enumerate(features, start=1):
            if feature.get("type") != "Feature":
                raise ValueError(f"Zone feature {number} is not a Feature")

            properties = feature.get("properties") or {}
            geometry = feature.get("geometry") or {}

            required_properties = {
                "zone_id", "zone_type", "area_sq_km",
                "grid_row", "grid_column",
            }
            missing = required_properties - set(properties)

            if missing:
                raise ValueError(
                    f"Zone feature {number} is missing properties: {sorted(missing)}"
                )

            zone_id = properties["zone_id"]

            if not zone_id or zone_id in zone_ids:
                raise ValueError(f"Missing or duplicate zone_id: {zone_id}")

            if properties["zone_type"] not in VALID_ZONE_TYPES:
                raise ValueError(f"Invalid zone type for {zone_id}")

            if float(properties["area_sq_km"]) <= 0:
                raise ValueError(f"Invalid area for {zone_id}")

            if geometry.get("type") != "Polygon":
                raise ValueError(f"Zone {zone_id} must have Polygon geometry")

            coordinates = geometry.get("coordinates")

            if (
                not isinstance(coordinates, list)
                or not coordinates
                or not isinstance(coordinates[0], list)
                or len(coordinates[0]) < 4
            ):
                raise ValueError(f"Zone {zone_id} has invalid polygon coordinates")

            zone_ids.add(zone_id)

        if len(zone_ids) != EXPECTED_ZONES:
            raise ValueError(
                f"Expected {EXPECTED_ZONES} zones, found {len(zone_ids)}"
            )

        # 3. Validate movement CSV columns and every movement record.
        movement_count = 0
        movement_zone_ids = set()

        with MOVEMENT_FILE.open(
            newline="", encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("Movement CSV has no header")

            missing = MOVEMENT_COLUMNS - set(reader.fieldnames)
            if missing:
                raise ValueError(
                    f"Movement CSV missing columns: {sorted(missing)}"
                )

            for row_number, row in enumerate(reader, start=2):
                movement_count += 1

                for column in MOVEMENT_COLUMNS:
                    if not row.get(column, "").strip():
                        raise ValueError(
                            f"Movement CSV row {row_number}: empty {column}"
                        )

                datetime.fromisoformat(row["timestamp"])

                if row["zone_type"] not in VALID_ZONE_TYPES:
                    raise ValueError(
                        f"Movement CSV row {row_number}: invalid zone_type"
                    )

                if row["activity"] not in VALID_ACTIVITIES:
                    raise ValueError(
                        f"Movement CSV row {row_number}: invalid activity"
                    )

                latitude = float(row["latitude"])
                longitude = float(row["longitude"])

                if not -90 <= latitude <= 90:
                    raise ValueError(
                        f"Movement CSV row {row_number}: invalid latitude"
                    )

                if not -180 <= longitude <= 180:
                    raise ValueError(
                        f"Movement CSV row {row_number}: invalid longitude"
                    )

                movement_zone_ids.add(row["zone_id"])

        if movement_count != EXPECTED_MOVEMENT_ROWS:
            raise ValueError(
                f"Expected {EXPECTED_MOVEMENT_ROWS} movement records, "
                f"found {movement_count}"
            )

        unknown_movement_zones = movement_zone_ids - zone_ids
        if unknown_movement_zones:
            raise ValueError(
                f"Movement data references unknown zones: "
                f"{sorted(unknown_movement_zones)}"
            )

        # 4. Validate store CSV columns, IDs, types and zone references.
        store_count = 0
        store_ids = set()
        store_zone_ids = set()

        with STORES_FILE.open(
            newline="", encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames:
                raise ValueError("Stores CSV has no header")

            missing = STORE_COLUMNS - set(reader.fieldnames)
            if missing:
                raise ValueError(
                    f"Stores CSV missing columns: {sorted(missing)}"
                )

            for row_number, row in enumerate(reader, start=2):
                store_count += 1

                for column in STORE_COLUMNS:
                    if not row.get(column, "").strip():
                        raise ValueError(
                            f"Stores CSV row {row_number}: empty {column}"
                        )

                store_id = row["store_id"]

                if store_id in store_ids:
                    raise ValueError(f"Duplicate store_id: {store_id}")

                if row["store_type"] not in VALID_STORE_TYPES:
                    raise ValueError(
                        f"Stores CSV row {row_number}: invalid store_type"
                    )

                float(row["x_m"])
                float(row["y_m"])

                latitude = float(row["latitude"])
                longitude = float(row["longitude"])

                if not -90 <= latitude <= 90:
                    raise ValueError(
                        f"Stores CSV row {row_number}: invalid latitude"
                    )

                if not -180 <= longitude <= 180:
                    raise ValueError(
                        f"Stores CSV row {row_number}: invalid longitude"
                    )

                store_ids.add(store_id)
                store_zone_ids.add(row["zone_id"])

        if store_count != EXPECTED_STORES:
            raise ValueError(
                f"Expected {EXPECTED_STORES} stores, found {store_count}"
            )

        unknown_store_zones = store_zone_ids - zone_ids
        if unknown_store_zones:
            raise ValueError(
                f"Stores reference unknown zones: {sorted(unknown_store_zones)}"
            )

        result = {
            "movement_records": movement_count,
            "stores": store_count,
            "zones": len(zone_ids),
            "movement_zones_referenced": len(movement_zone_ids),
            "store_zones_referenced": len(store_zone_ids),
        }

        print("GeoPulse input data validation passed:", result)
        return result

    @task
    def run_api_tests():
        if not API_PYTHON.exists():
            raise FileNotFoundError(
                f"API Python environment not found: {API_PYTHON}"
            )

        subprocess.run(
            [str(API_PYTHON), "-m", "pytest", "test_api.py", "-q"],
            cwd=API_DIR,
            check=True,
        )

        return "API test suite completed successfully"

    validate_input_data() >> run_api_tests()


geopulse_validation_pipeline()
