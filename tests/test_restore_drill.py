import os
import sqlite3
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from restore_drill import make_demo_db, run_drill  # noqa: E402


class RestoreDrillTest(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".db")
        os.close(fd)
        make_demo_db(self.path)

    def tearDown(self):
        os.unlink(self.path)

    def test_demo_drill_passes(self):
        r = run_drill(self.path, {"min_rows": {"users": 50, "orders": 200}})
        self.assertEqual(r["verdict"], "PASS")
        self.assertEqual(r["row_counts"], {"orders": 200, "users": 50})
        self.assertTrue(r["row_counts_match_source"])

    def test_impossible_invariant_fails(self):
        r = run_drill(self.path, {"min_rows": {"users": 9999}})
        self.assertEqual(r["verdict"], "FAIL")

    def test_source_untouched(self):
        before = os.path.getmtime(self.path)
        run_drill(self.path)
        conn = sqlite3.connect(self.path)
        self.assertEqual(
            conn.execute("SELECT COUNT(*) FROM users").fetchone()[0], 50)
        conn.close()
        self.assertEqual(os.path.getmtime(self.path), before)


if __name__ == "__main__":
    unittest.main()
