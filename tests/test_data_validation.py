
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import data_manager


def valid_data():
    """Return a small valid dataset for validation tests."""

    return {
        "branches": {
            "B01": "Bangalore",
            "B02": "Chennai"
        },
        "sku_master": {
            "R001": {
                "unit_cost": 10.0,
                "pack_size": 5
            }
        },
        "limits": {
            ("B01", "R001"): {
                "min_stock": 10,
                "max_stock": 50
            },
            ("B02", "R001"): {
                "min_stock": 10,
                "max_stock": 50
            }
        },
        "stock": {
            ("B01", "R001"): 20,
            ("B02", "R001"): 30
        },
        "distances": {
            ("B01", "B02"): 100.0,
            ("B02", "B01"): 100.0
        },
        "sales": {
            ("B01", "R001"): [
                {
                    "date": "2026-11-01",
                    "quantity_sold": 5
                }
            ]
        },
        "reorders": {
            ("B02", "R001"): [
                {
                    "reorder_quantity": 10,
                    "status": "OPEN"
                }
            ]
        }
    }


class TestDataValidation(unittest.TestCase):

    def test_valid_data_passes(self):
        data = valid_data()

        is_valid, messages = data_manager.validate_data(data)

        self.assertTrue(is_valid)
        self.assertEqual(
            messages,
            ["All data validations passed."]
        )

    def test_negative_unit_cost_rejected(self):
        data = valid_data()
        data["sku_master"]["R001"]["unit_cost"] = -10

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Negative unit cost" in error for error in errors)
        )

    def test_zero_pack_size_rejected(self):
        data = valid_data()
        data["sku_master"]["R001"]["pack_size"] = 0

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Invalid pack size" in error for error in errors)
        )

    def test_negative_stock_rejected(self):
        data = valid_data()
        data["stock"][("B01", "R001")] = -5

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Negative stock quantity" in error for error in errors)
        )

    def test_unknown_branch_rejected(self):
        data = valid_data()
        data["stock"][("B99", "R001")] = 10

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Unknown branch in stock" in error for error in errors)
        )

    def test_unknown_sku_rejected(self):
        data = valid_data()
        data["stock"][("B01", "UNKNOWN")] = 10

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Unknown SKU in stock" in error for error in errors)
        )

    def test_stock_and_limits_mismatch_rejected(self):
        data = valid_data()
        del data["limits"][("B01", "R001")]

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Stock and limits entries do not match" in error
                for error in errors)
        )

    def test_maximum_below_minimum_rejected(self):
        data = valid_data()
        data["limits"][("B01", "R001")] = {
            "min_stock": 50,
            "max_stock": 20
        }

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Maximum below minimum" in error for error in errors)
        )

    def test_negative_distance_rejected(self):
        data = valid_data()
        data["distances"][("B01", "B02")] = -10

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Invalid distance" in error for error in errors)
        )

    def test_negative_sales_rejected(self):
        data = valid_data()
        data["sales"][("B01", "R001")][0]["quantity_sold"] = -5

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Negative sales quantity" in error for error in errors)
        )

    def test_invalid_sales_date_rejected(self):
        data = valid_data()
        data["sales"][("B01", "R001")][0]["date"] = "not-a-date"

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Invalid sales date" in error for error in errors)
        )

    def test_invalid_reorder_status_rejected(self):
        data = valid_data()
        data["reorders"][("B02", "R001")][0]["status"] = "PENDING"

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Invalid reorder status" in error for error in errors)
        )

    def test_negative_reorder_quantity_rejected(self):
        data = valid_data()
        data["reorders"][("B02", "R001")][0]["reorder_quantity"] = -10

        is_valid, errors = data_manager.validate_data(data)

        self.assertFalse(is_valid)
        self.assertTrue(
            any("Negative reorder quantity" in error for error in errors)
        )

    def test_missing_csv_file_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch.object(
                data_manager, "DATA_FOLDER", Path(temp_dir)
            ):
                with self.assertRaises(FileNotFoundError):
                    data_manager.read_csv("stock.csv")

    def test_missing_csv_column_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)

            (folder / "stock.csv").write_text(
                "branch_id,sku_code\nB01,R001\n",
                encoding="utf-8"
            )

            with patch.object(data_manager, "DATA_FOLDER", folder):
                with self.assertRaisesRegex(
                    ValueError, "missing columns"
                ):
                    data_manager.read_csv("stock.csv")

    def test_invalid_integer_rejected(self):
        with self.assertRaises(ValueError):
            data_manager.to_int(
                "abc", "stock.csv", "quantity"
            )

    def test_duplicate_stock_records_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            folder = Path(temp_dir)

            (folder / "stock.csv").write_text(
                "branch_id,sku_code,quantity\n"
                "B01,R001,20\n"
                "B01,R001,30\n",
                encoding="utf-8"
            )

            with patch.object(data_manager, "DATA_FOLDER", folder):
                with self.assertRaisesRegex(
                    ValueError, "Duplicate record"
                ):
                    data_manager.load_stock()


if __name__ == "__main__":
    unittest.main(verbosity=2)
