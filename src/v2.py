import json
import sys
from typing import Any, Dict, List

import starter


def solve(item: Any) -> Dict[str, Any]:
    """Compute checkout pricing for a single order item (v2 with eligible)."""
    item_id, subtotal, shipping = starter.parse_base_order(item)
    if subtotal is None or shipping is None or not isinstance(item_id, str):
        return {"id": item_id, "error": "INVALID_INPUT"}

    if "eligible" not in item:
        return {"id": item_id, "error": "INVALID_INPUT"}

    eligible = item["eligible"]
    if not starter.is_valid_amount(eligible) or eligible > subtotal:
        return {"id": item_id, "error": "INVALID_INPUT"}

    automatic_discount = starter.calc_automatic_discount(eligible)
    voucher_discount = 0
    final_shipping = starter.calc_shipping(subtotal, shipping)
    return starter.build_result(item_id, subtotal, automatic_discount, voucher_discount, final_shipping)


def process_orders(rows: List[Any]) -> List[Dict[str, Any]]:
    """Process a list of order items independently."""
    return starter.process_orders(rows, solver=solve)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = json.load(sys.stdin)
    print(json.dumps(process_orders(rows), ensure_ascii=False))
