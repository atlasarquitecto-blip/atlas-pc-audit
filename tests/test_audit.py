import unittest
from unittest.mock import patch
import shutil
import audit

class AuditTests(unittest.TestCase):
    def test_usage(self):
        self.assertEqual(audit.usage(8*audit.GIB, 2*audit.GIB)["used_percent"], 75.0)
        self.assertEqual(audit.usage(8*audit.GIB, 2*audit.GIB)["status"], "WARNING")
    def test_thresholds(self):
        self.assertEqual(audit.status(74.99), "OK")
        self.assertEqual(audit.status(90), "CRITICAL")
        self.assertEqual(audit.status(None), "UNKNOWN")
    def test_invalid(self):
        for args in [(None, None), (0, 0), (2, 3), (2, -1)]:
            self.assertEqual(audit.usage(*args)["status"], "UNKNOWN")
    def test_schema_and_privacy(self):
        with patch.object(audit, "memory_bytes", return_value=(8*audit.GIB,4*audit.GIB)), patch.object(shutil, "disk_usage", return_value=shutil._ntuple_diskusage(10*audit.GIB, 4*audit.GIB, 6*audit.GIB)):
            report = audit.collect("/private/example")
            self.assertEqual(set(report), {"schema","os","architecture","logical_cpus","memory","disk"})
            self.assertNotIn("/private/example", str(report))
    def test_live(self):
        self.assertEqual(audit.collect()["schema"], 1)

if __name__ == "__main__":
    unittest.main()
