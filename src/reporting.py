
import csv
from pathlib import Path

# Create a reports folder in the project
PROJECT_FOLDER = Path(__file__).resolve().parent.parent
REPORT_FOLDER = PROJECT_FOLDER / "reports"

REPORT_FOLDER.mkdir(exist_ok=True)


def save_report(filename, records, fieldnames):
    """Save records into a CSV report."""

    filepath = REPORT_FOLDER / filename

    with open(filepath, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(records)

    print(f"Report saved: {filepath}")


def generate_transfer_report(transfers):
    """Save all stock transfers."""

    fields = [
        "source",
        "destination",
        "sku_code",
        "quantity",
        "distance",
        "transfer_value"
    ]

    save_report(
        "transfer_report.csv",
        transfers,
        fields
    )


def generate_reorder_report(reorders):
    """Save all newly generated supplier orders."""

    fields = [
        "branch_id",
        "sku_code",
        "reorder_quantity",
        "status"
    ]

    save_report(
        "reorder_report.csv",
        reorders,
        fields
    )


def generate_remaining_needs_report(remaining_needs):
    """Save shortages remaining after transfers."""

    fields = [
        "branch_id",
        "sku_code",
        "remaining_need"
    ]

    save_report(
        "remaining_needs.csv",
        remaining_needs,
        fields
    )


def generate_all_reports(transfers, reorders, remaining_needs):
    """Generate all three project reports."""

    generate_transfer_report(transfers)
    generate_reorder_report(reorders)
    generate_remaining_needs_report(remaining_needs)
