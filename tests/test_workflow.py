
import csv
import subprocess
import sys
import unittest
from pathlib import Path


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[1]

REPORTS_DIR = PROJECT_ROOT / "reports"

EXPECTED_REPORTS = [
    "transfer_report.csv",
    "reorder_report.csv",
    "remaining_needs.csv"
]


class TestCompleteWorkflow(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        """Run the complete replenishment application once."""

        result = subprocess.run(
            [sys.executable, "src/main.py"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True
        )

        cls.return_code = result.returncode
        cls.output = result.stdout
        cls.error = result.stderr

    def test_main_program_runs_successfully(self):
        """Check whether the complete application executes."""

        self.assertEqual(
            self.return_code,
            0,
            msg=f"Application failed:\n{self.error}"
        )

        self.assertIn(
            "Replenishment process completed successfully!",
            self.output
        )

    def test_all_reports_are_generated(self):
        """Check whether all three output reports exist."""

        for report_name in EXPECTED_REPORTS:
            report_path = REPORTS_DIR / report_name

            self.assertTrue(
                report_path.exists(),
                msg=f"{report_name} was not generated."
            )

            self.assertGreater(
                report_path.stat().st_size,
                0,
                msg=f"{report_name} is empty."
            )

    def test_report_headers_and_data(self):
        """Check report structure and generated records."""

        # Check reorder report
        reorder_path = REPORTS_DIR / "reorder_report.csv"

        with open(reorder_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

            self.assertEqual(
                reader.fieldnames,
                ["branch_id", "sku_code", "reorder_quantity", "status"]
            )

            for row in rows:
                self.assertGreater(
                    int(row["reorder_quantity"]), 0
                )

                self.assertEqual(row["status"], "NEW")

        # Check remaining needs report
        needs_path = REPORTS_DIR / "remaining_needs.csv"

        with open(needs_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            rows = list(reader)

            self.assertEqual(
                reader.fieldnames,
                ["branch_id", "sku_code", "remaining_need"]
            )

            for row in rows:
                self.assertGreater(
                    int(row["remaining_need"]), 0
                )

        # Check transfer report is readable and contains records
        transfer_path = REPORTS_DIR / "transfer_report.csv"

        with open(transfer_path, "r", newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)
            transfer_rows = list(reader)

            self.assertIsNotNone(reader.fieldnames)
            self.assertGreater(len(reader.fieldnames), 0)

            for row in transfer_rows:
                self.assertTrue(all(value != "" for value in row.values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
