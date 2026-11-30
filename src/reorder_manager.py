
def generate_reorders(data, remaining_needs):
    """Generate supplier reorders for remaining shortages."""

    new_reorders = []

    sku_master = data["sku_master"]
    existing_reorders = data["reorders"]

    for need in remaining_needs:

        branch = need["branch_id"]
        sku = need["sku_code"]
        remaining_quantity = need["remaining_need"]

        if remaining_quantity <= 0:
            continue

        key = (branch, sku)

        # Check for an existing OPEN reorder
        has_open_reorder = any(
            order["status"].upper() == "OPEN"
            for order in existing_reorders.get(key, [])
        )

        if has_open_reorder:
            continue

        # Get product pack size
        pack_size = sku_master[sku]["pack_size"]

        # Round UP to a complete pack
        reorder_quantity = (
            (remaining_quantity + pack_size - 1) // pack_size
        ) * pack_size

        new_reorders.append({
            "branch_id": branch,
            "sku_code": sku,
            "reorder_quantity": reorder_quantity,
            "status": "NEW"
        })

    return new_reorders
