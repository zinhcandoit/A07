import json
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple

MAX_AMOUNT = 1_000_000_000
AUTO_DISCOUNT_THRESHOLD = 540_000
AUTO_DISCOUNT_CAP = 100_000
FREE_SHIPPING_THRESHOLD = 1_110_000


def is_valid_amount(value: Any) -> bool:
    """Return True iff value is a non-boolean int in [0, 1_000_000_000]."""
    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= MAX_AMOUNT


def parse_base_order(item: Any) -> Tuple[Optional[str], Optional[int], Optional[int]]:
    """Validate common order fields (id, subtotal, shipping)."""
    if not isinstance(item, dict):
        return None, None, None

    item_id = item.get("id")
    if not isinstance(item_id, str) or item_id == "":
        return item_id, None, None

    if "subtotal" not in item or "shipping" not in item:
        return item_id, None, None

    subtotal = item["subtotal"]
    shipping = item["shipping"]
    if not is_valid_amount(subtotal) or not is_valid_amount(shipping):
        return item_id, None, None

    return item_id, subtotal, shipping


def calc_automatic_discount(amount: int) -> int:
    """Compute automatic discount (10% floor, capped at 100,000) for a given amount."""
    if amount <= AUTO_DISCOUNT_THRESHOLD:
        return 0
    return min(amount // 10, AUTO_DISCOUNT_CAP)


def calc_shipping(subtotal: int, shipping: int) -> int:
    """Apply free shipping when pre-discount subtotal reaches 1,110,000."""
    return 0 if subtotal >= FREE_SHIPPING_THRESHOLD else shipping


def build_result(
    item_id: str,
    subtotal: int,
    automatic_discount: int,
    voucher_discount: int,
    shipping: int,
) -> Dict[str, Any]:
    """Build final checkout response dictionary."""
    total = subtotal - automatic_discount - voucher_discount + shipping
    return {
        "id": item_id,
        "automatic_discount": automatic_discount,
        "voucher_discount": voucher_discount,
        "shipping": shipping,
        "total": total,
    }


def solve(item: Any) -> Dict[str, Any]:
    """Compute checkout pricing for a single order item (v1)."""
    item_id, subtotal, shipping = parse_base_order(item)
    if subtotal is None or shipping is None or not isinstance(item_id, str):
        return {"id": item_id, "error": "INVALID_INPUT"}

    automatic_discount = calc_automatic_discount(subtotal)
    voucher_discount = 0
    final_shipping = calc_shipping(subtotal, shipping)
    return build_result(item_id, subtotal, automatic_discount, voucher_discount, final_shipping)


def process_orders(
    rows: List[Any], solver: Callable[[Any], Dict[str, Any]] = solve
) -> List[Dict[str, Any]]:
    """Process a list of order items independently."""
    return [solver(item) for item in rows]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            rows = json.load(f)
    else:
        rows = json.load(sys.stdin)
    print(json.dumps(process_orders(rows), ensure_ascii=False))
