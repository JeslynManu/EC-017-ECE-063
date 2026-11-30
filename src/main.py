
import sys

from data_manager import load_data, validate_data

from replenishment import (
    analyse_stock,
    allocate_transfers,
    calculate_average_daily_sales,
    calculate_days_of_cover,
    identify_fast_movers,
    prioritise_shortages,
    apply_fast_mover_limits
)

from reorder_manager import generate_reorders
from reporting import generate_all_reports


def main():

    # 1. Load and validate data
    try:
        data = load_data()
    except (FileNotFoundError, ValueError, KeyError) as error:
        print("\nDATA LOADING FAILED")
        print(error)
        return 1

    is_valid, messages = validate_data(data)

    if not is_valid:
        print("\nDATA VALIDATION FAILED")

        for message in messages:
            print(message)

        return 1

    print("Data validation successful.")

    # 2. Calculate average daily sales
    average_sales = calculate_average_daily_sales(data)

    # 3. Calculate Days of Cover
    days_of_cover = calculate_days_of_cover(
        data, average_sales
    )

    # 4. Identify fast movers
    fast_movers = identify_fast_movers(average_sales)

    # 5. Apply temporary fast-mover limits
    run_data = data.copy()

    run_data["limits"] = apply_fast_mover_limits(
        data, average_sales
    )

    # 6. Detect shortages and surpluses
    shortages, surpluses = analyse_stock(run_data)

    # 7. Prioritise shortages
    shortages = prioritise_shortages(
        shortages, days_of_cover
    )

    # 8. Allocate transfers
    transfers, remaining_needs, updated_stock = (
        allocate_transfers(run_data, shortages)
    )

    # 9. Generate supplier reorders
    new_reorders = generate_reorders(
        run_data, remaining_needs
    )

    # 10. Display summary
    print("\n===== REPLENISHMENT SUMMARY =====")

    print("Branches:", len(data["branches"]))
    print("Products:", len(data["sku_master"]))
    print("Shortages:", len(shortages))
    print("Surpluses:", len(surpluses))
    print("Transfers:", len(transfers))
    print("New supplier reorders:", len(new_reorders))

    # 11. Display Days of Cover
    print("\n===== DAYS OF COVER =====")

    for key, days in sorted(days_of_cover.items()):

        if days == float("inf"):
            print(f"{key}: No sales recorded")
        else:
            print(f"{key}: {days:.2f} days")

    # 12. Display fast movers
    print("\n===== FAST MOVERS =====")

    if fast_movers:

        for key in fast_movers:
            print(
                f"{key}: "
                f"{average_sales[key]:.2f} units/day"
            )

    else:
        print("No fast movers identified.")

    # 13. Generate reports
    try:
        generate_all_reports(
            transfers,
            new_reorders,
            remaining_needs
        )
    except (OSError, ValueError) as error:
        print("\nREPORT GENERATION FAILED")
        print(error)
        return 1

    print("\nReplenishment process completed successfully!")

    return 0


if __name__ == "__main__":
    sys.exit(main())
