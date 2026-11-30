
import csv
import math
from datetime import datetime
from pathlib import Path


DATA_FOLDER = Path(__file__).resolve().parent.parent / "data"


# Required columns for every input CSV file
REQUIRED_COLUMNS = {
    "branches.csv": [
        "branch_id", "branch_name"
    ],
    "distances.csv": [
        "from_branch", "to_branch", "distance_km"
    ],
    "sku_master.csv": [
        "sku_code", "unit_cost", "pack_size"
    ],
    "branch_sku_limits.csv": [
        "branch_id", "sku_code", "min_stock", "max_stock"
    ],
    "stock.csv": [
        "branch_id", "sku_code", "quantity"
    ],
    "sales.csv": [
        "branch_id", "sku_code", "date", "quantity_sold"
    ],
    "reorders.csv": [
        "branch_id", "sku_code", "reorder_quantity", "status"
    ]
}


def read_csv(filename):
    """Read a CSV file and validate its required columns."""

    filepath = DATA_FOLDER / filename

    if not filepath.exists():
        raise FileNotFoundError(
            f"Required data file not found: {filepath}"
        )

    if filename not in REQUIRED_COLUMNS:
        raise ValueError(f"Unknown CSV file: {filename}")

    with open(filepath, "r", newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(f"{filename} is empty or has no header.")

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS[filename]
            if column not in reader.fieldnames
        ]

        if missing_columns:
            raise ValueError(
                f"{filename} is missing columns: {missing_columns}"
            )

        rows = []

        for row_number, row in enumerate(reader, start=2):

            # Ignore completely blank lines
            if not row or all(
                value is None or not str(value).strip()
                for value in row.values()
            ):
                continue

            for column in REQUIRED_COLUMNS[filename]:
                value = row.get(column)

                if value is None or not str(value).strip():
                    raise ValueError(
                        f"{filename}, row {row_number}: "
                        f"Missing value in '{column}'."
                    )

            rows.append(row)

        return rows


def to_int(value, filename, field):
    """Convert a value to an integer with a useful error message."""

    try:
        number = float(value)

        if not math.isfinite(number) or not number.is_integer():
            raise ValueError

        return int(number)

    except (ValueError, TypeError):
        raise ValueError(
            f"{filename}: Invalid integer in '{field}': {value}"
        )


def to_float(value, filename, field):
    """Convert a value to a finite floating-point number."""

    try:
        number = float(value)

        if not math.isfinite(number):
            raise ValueError

        return number

    except (ValueError, TypeError):
        raise ValueError(
            f"{filename}: Invalid number in '{field}': {value}"
        )


def check_duplicate(mapping, key, filename):
    """Reject duplicate records instead of silently overwriting them."""

    if key in mapping:
        raise ValueError(
            f"{filename}: Duplicate record found for {key}."
        )


def load_branches():
    """Load branch IDs and names."""

    rows = read_csv("branches.csv")
    branches = {}

    for row in rows:
        branch_id = row["branch_id"].strip()
        branch_name = row["branch_name"].strip()

        check_duplicate(branches, branch_id, "branches.csv")

        branches[branch_id] = branch_name

    return branches


def load_distances():
    """Load distances and make them accessible in both directions."""

    rows = read_csv("distances.csv")
    distances = {}
    seen_pairs = set()

    for row in rows:
        branch1 = row["from_branch"].strip()
        branch2 = row["to_branch"].strip()

        if branch1 == branch2:
            raise ValueError(
                f"distances.csv: A branch cannot have a distance "
                f"to itself: {branch1}"
            )

        pair = tuple(sorted((branch1, branch2)))

        if pair in seen_pairs:
            raise ValueError(
                f"distances.csv: Duplicate distance record for {pair}."
            )

        seen_pairs.add(pair)

        distance = to_float(
            row["distance_km"],
            "distances.csv",
            "distance_km"
        )

        distances[(branch1, branch2)] = distance
        distances[(branch2, branch1)] = distance

    return distances


def load_sku_master():
    """Load product costs and pack sizes."""

    rows = read_csv("sku_master.csv")
    sku_master = {}

    for row in rows:
        sku = row["sku_code"].strip()

        check_duplicate(sku_master, sku, "sku_master.csv")

        sku_master[sku] = {
            "unit_cost": to_float(
                row["unit_cost"], "sku_master.csv", "unit_cost"
            ),
            "pack_size": to_int(
                row["pack_size"], "sku_master.csv", "pack_size"
            )
        }

    return sku_master


def load_limits():
    """Load minimum and maximum stock limits."""

    rows = read_csv("branch_sku_limits.csv")
    limits = {}

    for row in rows:
        branch = row["branch_id"].strip()
        sku = row["sku_code"].strip()
        key = (branch, sku)

        check_duplicate(limits, key, "branch_sku_limits.csv")

        limits[key] = {
            "min_stock": to_int(
                row["min_stock"],
                "branch_sku_limits.csv",
                "min_stock"
            ),
            "max_stock": to_int(
                row["max_stock"],
                "branch_sku_limits.csv",
                "max_stock"
            )
        }

    return limits


def load_stock():
    """Load current stock quantities."""

    rows = read_csv("stock.csv")
    stock = {}

    for row in rows:
        branch = row["branch_id"].strip()
        sku = row["sku_code"].strip()
        key = (branch, sku)

        check_duplicate(stock, key, "stock.csv")

        stock[key] = to_int(
            row["quantity"], "stock.csv", "quantity"
        )

    return stock


def load_sales():
    """Load sales history for each branch and product."""

    rows = read_csv("sales.csv")
    sales = {}

    for row in rows:
        branch = row["branch_id"].strip()
        sku = row["sku_code"].strip()
        key = (branch, sku)

        date = row["date"].strip()

        try:
            datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            raise ValueError(
                f"sales.csv: Invalid date '{date}'. "
                f"Expected YYYY-MM-DD."
            )

        quantity_sold = to_int(
            row["quantity_sold"],
            "sales.csv",
            "quantity_sold"
        )

        if key not in sales:
            sales[key] = []

        sales[key].append({
            "date": date,
            "quantity_sold": quantity_sold
        })

    return sales


def load_reorders():
    """Load existing supplier reorder records."""

    rows = read_csv("reorders.csv")
    reorders = {}

    for row in rows:
        branch = row["branch_id"].strip()
        sku = row["sku_code"].strip()
        key = (branch, sku)

        quantity = to_int(
            row["reorder_quantity"],
            "reorders.csv",
            "reorder_quantity"
        )

        status = row["status"].strip().upper()

        if key not in reorders:
            reorders[key] = []

        reorders[key].append({
            "reorder_quantity": quantity,
            "status": status
        })

    return reorders


def load_data():
    """Load all project data into one dictionary."""

    data = {
        "branches": load_branches(),
        "distances": load_distances(),
        "sku_master": load_sku_master(),
        "limits": load_limits(),
        "stock": load_stock(),
        "sales": load_sales(),
        "reorders": load_reorders()
    }

    return data


def validate_data(data):
    """Validate all loaded project data."""

    errors = []

    branches = data["branches"]
    sku_master = data["sku_master"]
    limits = data["limits"]
    stock = data["stock"]
    distances = data["distances"]
    sales = data["sales"]
    reorders = data["reorders"]

    # 1. Validate branches
    for branch_id, branch_name in branches.items():
        if not branch_id.strip():
            errors.append("Empty branch ID.")

        if not branch_name.strip():
            errors.append(f"Empty branch name: {branch_id}")

    # 2. Validate product information
    for sku, details in sku_master.items():

        if not sku.strip():
            errors.append("Empty SKU code.")

        if not math.isfinite(details["unit_cost"]):
            errors.append(f"Invalid unit cost: {sku}")
        elif details["unit_cost"] < 0:
            errors.append(f"Negative unit cost: {sku}")

        if details["pack_size"] <= 0:
            errors.append(f"Invalid pack size: {sku}")

    # 3. Validate stock limits
    for key, values in limits.items():
        branch, sku = key

        if branch not in branches:
            errors.append(f"Unknown branch in limits: {branch}")

        if sku not in sku_master:
            errors.append(f"Unknown SKU in limits: {sku}")

        if values["min_stock"] < 0:
            errors.append(f"Negative minimum stock: {key}")

        if values["max_stock"] < 0:
            errors.append(f"Negative maximum stock: {key}")

        if values["max_stock"] < values["min_stock"]:
            errors.append(f"Maximum below minimum: {key}")

    # 4. Validate stock quantities
    for key, quantity in stock.items():
        branch, sku = key

        if branch not in branches:
            errors.append(f"Unknown branch in stock: {branch}")

        if sku not in sku_master:
            errors.append(f"Unknown SKU in stock: {sku}")

        if quantity < 0:
            errors.append(f"Negative stock quantity: {key}")

    # 5. Check stock and limits have matching entries
    if set(stock.keys()) != set(limits.keys()):
        errors.append("Stock and limits entries do not match.")

    # 6. Validate distances
    for (branch1, branch2), distance in distances.items():

        if branch1 not in branches or branch2 not in branches:
            errors.append(
                f"Unknown branch in distance: {branch1}, {branch2}"
            )

        if not math.isfinite(distance) or distance < 0:
            errors.append(
                f"Invalid distance: {branch1}, {branch2}"
            )

    # 7. Validate sales records
    for key, records in sales.items():
        branch, sku = key

        if branch not in branches or sku not in sku_master:
            errors.append(f"Invalid sales entry: {key}")

        for record in records:

            if record["quantity_sold"] < 0:
                errors.append(f"Negative sales quantity: {key}")

            try:
                datetime.strptime(record["date"], "%Y-%m-%d")
            except (ValueError, TypeError):
                errors.append(f"Invalid sales date: {key}")

    # 8. Validate reorder records
    for key, records in reorders.items():
        branch, sku = key

        if branch not in branches or sku not in sku_master:
            errors.append(f"Invalid reorder entry: {key}")

        for record in records:

            if record["reorder_quantity"] < 0:
                errors.append(f"Negative reorder quantity: {key}")

            if record["status"] not in ("OPEN", "CLOSED"):
                errors.append(f"Invalid reorder status: {key}")

    # Return validation result
    if errors:
        return False, errors

    return True, ["All data validations passed."]
