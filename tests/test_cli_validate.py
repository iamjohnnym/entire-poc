import os
import subprocess
import tempfile
import unittest


class ValidateCliTest(unittest.TestCase):
    def _run_validate(self, path: str):
        env = os.environ.copy()
        env["PYTHONPATH"] = "src"
        return subprocess.run(
            ["python", "-m", "invoice_tool", "validate", "-i", path],
            capture_output=True,
            text=True,
            env=env,
        )

    def test_validate_success(self):
        result = self._run_validate("fixtures/invoices/invoice1.csv")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout, "OK\n")

    def test_validate_failure_qty(self):
        with tempfile.NamedTemporaryFile("w", delete=False, newline="") as tmp:
            tmp.write("sku,description,qty,unit_price,discount_pct,tax_pct\n")
            tmp.write("X,Invalid item,0,10.00,0,0\n")
            temp_path = tmp.name
        try:
            result = self._run_validate(temp_path)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, "")
            self.assertEqual(result.stderr, "ERROR: line 2: qty must be >= 1\n")
        finally:
            os.unlink(temp_path)
