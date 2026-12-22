
import sys
import unittest
from pathlib import Path

# Add the spatial directory to the Python import path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
SPATIAL_DIR = PROJECT_ROOT / "spatial"

sys.path.insert(0, str(SPATIAL_DIR))

from load_data import validate_columns


class MockDataFrame:
    """Lightweight DataFrame substitute for schema validation tests."""

    def __init__(self, columns):
        self.columns = columns


class TestValidateColumns(unittest.TestCase):

    def test_all_required_columns_present(self):
        df = MockDataFrame([
            "DeviceID", "Timestamp", "Lat", "Long"
        ])

        # No exception should occur
        validate_columns(
            df,
            ["DeviceID", "Timestamp", "Lat", "Long"],
            "GPS pings data"
        )

    def test_missing_required_column(self):
        df = MockDataFrame([
            "DeviceID", "Timestamp", "Lat"
        ])

        with self.assertRaises(ValueError) as context:
            validate_columns(
                df,
                ["DeviceID", "Timestamp", "Lat", "Long"],
                "GPS pings data"
            )

        self.assertIn("Long", str(context.exception))

    def test_multiple_missing_columns(self):
        df = MockDataFrame(["DeviceID"])

        with self.assertRaises(ValueError) as context:
            validate_columns(
                df,
                ["DeviceID", "Timestamp", "Lat", "Long"],
                "GPS pings data"
            )

        error_message = str(context.exception)

        self.assertIn("Lat", error_message)
        self.assertIn("Long", error_message)
        self.assertIn("Timestamp", error_message)


if __name__ == "__main__":
    unittest.main()
