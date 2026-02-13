import os
import subprocess
import unittest


class ComputeCliTest(unittest.TestCase):
    def test_compute_invoice1(self):
        env = os.environ.copy()
        env["PYTHONPATH"] = "src"
        result = subprocess.run(
            ["python", "-m", "invoice_tool", "compute", "-i", "fixtures/invoices/invoice1.csv"],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        expected = """{
  "subtotal": "151.82",
  "tax": "11.22",
  "total": "163.04"
}
"""
        self.assertEqual(result.stdout, expected)
