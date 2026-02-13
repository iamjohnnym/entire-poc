import json
import os
import subprocess
import unittest


class ReportCliTest(unittest.TestCase):
    def test_report_totals(self):
        env = os.environ.copy()
        env["PYTHONPATH"] = "src"
        result = subprocess.run(
            ["python", "-m", "invoice_tool", "report", "-d", "fixtures/invoices"],
            capture_output=True,
            text=True,
            env=env,
        )
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        data = json.loads(result.stdout)
        expected = {
            "files": [
                {"filename": "invoice1.csv", "total": "163.04"},
                {"filename": "invoice2.csv", "total": "270.88"},
                {"filename": "invoice3.csv", "total": "191.99"},
            ],
            "grand_totals": {
                "currency": "USD",
                "subtotal": "597.36",
                "tax": "28.55",
                "total": "625.91",
            },
            "top_skus_by_revenue": [
                {"sku": "B", "revenue": "313.93"},
                {"sku": "E", "revenue": "160.00"},
                {"sku": "C", "revenue": "71.39"},
            ],
        }
        self.assertEqual(data, expected)
