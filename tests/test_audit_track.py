"""Synthetic fixtures never use any actual game or map assets."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "assetto-corsa-track-builder" / "scripts" / "audit_track.py"
SPEC = importlib.util.spec_from_file_location("audit_track", SCRIPT)
audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(audit)


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, relative, contents):
        p = self.root / relative
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(contents, encoding="utf-8")
        return p

    def fixture(self):
        self.write("track/models.ini", "[MODEL_0]\nFILE=track.kn5\n")
        self.write("track/track.kn5", "synthetic-not-a-real-kn5")
        self.write("track/ui/ui_track.json", json.dumps({"name": "Synthetic", "pitboxes": "8"}))
        self.write("track/data/surfaces.ini", "[SURFACE_0]\nKEY=ROAD\nFRICTION=1.0\n")
        return self.root / "track"

    def test_metric_length_and_grade(self):
        p = self.write("route.csv", "x_m,y_m,z_m,width_m,station_m\n0,0,0,7,0\n3,4,12,7,13\n")
        r = audit.route(p)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["metrics"]["length_3d_m"], 13)
        self.assertEqual(r["metrics"]["max_grade_percent"], 240)
        self.assertTrue(r["warnings"])

    def test_nonfinite_and_duplicate(self):
        p = self.write("route.csv", "x_m,y_m,z_m\n0,0,0\n0,0,0\n2,0,nan\n")
        r = audit.route(p)
        self.assertEqual(len(r["errors"]), 2)
        self.assertEqual(r["metrics"]["duplicate_segments"], 1)

    def test_closed_circuit(self):
        p = self.write("route.csv", "x_m,y_m,z_m\n0,0,0\n3,0,0\n3,4,0\n0,0,0\n")
        r = audit.route(p, closed=True)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["metrics"]["length_3d_m"], 12)
        self.assertEqual(r["metrics"]["duplicate_segments"], 0)

    def test_legacy_metric_columns(self):
        p = self.write("route.csv", "x,y,z,travel,half_width\n0,0,0,0,3\n10,0,0,10,4\n")
        r = audit.route(p, legacy=True)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["metrics"]["min_width_m"], 6)
        self.assertEqual(r["metrics"]["max_width_m"], 8)

    def test_vertical_only_segment(self):
        p = self.write("route.csv", "x_m,y_m,z_m\n0,0,0\n0,0,1\n")
        self.assertEqual(audit.route(p)["metrics"]["vertical_segments"], 1)
        self.assertTrue(audit.route(p)["errors"])

    def test_package_success_not_runtime(self):
        r = audit.track(self.fixture(), minimum_pits=8)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["metrics"]["declared_pitboxes"], 8)
        self.assertFalse(r["runtime_verified"])

    def test_missing_model_and_not_enough_pits(self):
        root = self.fixture()
        (root / "track.kn5").unlink()
        r = audit.track(root, minimum_pits=9)
        self.assertTrue(any("Missing or empty" in e for e in r["errors"]))
        self.assertTrue(any("below required" in e for e in r["errors"]))

    def test_path_escape(self):
        root = self.fixture()
        self.write("outside.kn5", "synthetic")
        self.write("track/models.ini", "[MODEL_0]\nFILE=../outside.kn5\n")
        self.assertTrue(any("Unsafe relative" in e for e in audit.track(root)["errors"]))

    def test_invalid_surface(self):
        root = self.fixture()
        self.write("track/data/surfaces.ini", "[SURFACE_0]\nKEY=ROAD\nFRICTION=nan\n[SURFACE_1]\nKEY=road\nFRICTION=1\n")
        r = audit.track(root)
        self.assertTrue(any("FRICTION" in e for e in r["errors"]))
        self.assertTrue(any("duplicate" in e for e in r["errors"]))

    def test_cli_failure_is_nonzero(self):
        p = self.write("bad.csv", "a,b,c\n1,2,3\n")
        result = subprocess.run([sys.executable, str(SCRIPT), "route", str(p)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["status"], "fail")


if __name__ == "__main__":
    unittest.main()
