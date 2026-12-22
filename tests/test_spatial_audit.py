
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SPATIAL_DIR = PROJECT_ROOT / "spatial"

sys.path.insert(0, str(SPATIAL_DIR))

from sedona_session import get_sedona
from catchments import build_catchments
from spatial_audit import audit_catchments, make_synthetic_pings


class TestSpatialAudit(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.sedona = get_sedona("geopulse-spatial-tests")

        stores = cls.sedona.sql("""
            SELECT
                1 AS store_id,
                'Test Store' AS store_name,
                ST_Point(73.8410, 18.5250) AS store_geom
        """)

        cls.catchments = build_catchments(stores)

    @classmethod
    def tearDownClass(cls):
        if cls.sedona is not None:
            cls.sedona.stop()

    def test_catchment_geometry_is_valid(self):
        result = audit_catchments(self.catchments).first()

        self.assertTrue(result["is_valid"])

    def test_catchment_contains_store(self):
        result = audit_catchments(self.catchments).first()

        self.assertTrue(result["contains_store"])

    def test_synthetic_ping_count_and_coordinates(self):
        pings = make_synthetic_pings(self.sedona, 100)

        self.assertEqual(pings.count(), 100)

        invalid_coordinates = pings.filter(
            (pings.latitude < 18.458) |
            (pings.latitude > 18.577) |
            (pings.longitude < 73.799) |
            (pings.longitude > 73.916)
        ).count()

        self.assertEqual(invalid_coordinates, 0)


if __name__ == "__main__":
    unittest.main()
