import json
from pathlib import Path
from typing import Dict

import pandas as pd

USD_TO_VND = 24_700
SUPPORTED_CURRENCIES = {"VND", "USD"}
REASONS = ("DUPLICATE", "STATUS", "MISSING_AMOUNT", "NEGATIVE_AMOUNT", "CURRENCY")


def export_to_files(
    clean_df: pd.DataFrame,
    excluded_df: pd.DataFrame,
    summary: Dict,
    output_dir: str = ".",
) -> None:
    """Export clean.csv, excluded.csv, and summary.json."""
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(out_path / "clean.csv", index=False)
    excluded_df.to_csv(out_path / "excluded.csv", index=False)
    with open(out_path / "summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
        f.write("\n")


def cleaning_orders(filename: str) -> Dict[str, pd.DataFrame]:
    """Read orders CSV in row order and split into clean and excluded DataFrames."""
    orders_df = pd.read_csv(filename, dtype=str, keep_default_na=False)

    seen_order_ids = set()
    cleaned_rows = []
    excluded_rows = []

    for row_num, item in enumerate(orders_df.to_dict(orient="records"), start=2):
        order_id = item["order_id"].strip()
        customer_id = item["customer_id"].strip()
        status = item["status"].strip()
        amount_raw = item["amount"].strip()
        currency = item["currency"].strip()

        # Priority: DUPLICATE -> STATUS -> MISSING_AMOUNT -> NEGATIVE_AMOUNT -> CURRENCY
        if order_id in seen_order_ids:
            excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "DUPLICATE"})
            continue
        seen_order_ids.add(order_id)

        if status != "COMPLETED":
            excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "STATUS"})
            continue

        if amount_raw == "":
            excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"})
            continue

        try:
            amount = int(amount_raw)
        except ValueError:
            excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "MISSING_AMOUNT"})
            continue

        if amount < 0:
            excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "NEGATIVE_AMOUNT"})
            continue

        if currency not in SUPPORTED_CURRENCIES:
            excluded_rows.append({"row": row_num, "order_id": order_id, "reason": "CURRENCY"})
            continue

        revenue_vnd = amount * USD_TO_VND if currency == "USD" else amount
        cleaned_rows.append(
            {
                "order_id": order_id,
                "customer_id": customer_id,
                "revenue_vnd": revenue_vnd,
            }
        )

    clean_df = pd.DataFrame(cleaned_rows, columns=["order_id", "customer_id", "revenue_vnd"])
    excluded_df = pd.DataFrame(excluded_rows, columns=["row", "order_id", "reason"])
    return {"clean": clean_df, "excluded": excluded_df}


def calc_report(clean_df: pd.DataFrame) -> Dict:
    """Calculate summary metrics from the cleaned orders DataFrame."""
    if clean_df.empty:
        return {
            "valid_orders": 0,
            "revenue_vnd": 0,
            "revenue_by_customer": {},
        }

    total_revenue = int(clean_df["revenue_vnd"].sum())
    by_customer = (
        clean_df.groupby("customer_id", sort=True)["revenue_vnd"]
        .sum()
        .astype(int)
        .to_dict()
    )

    return {
        "valid_orders": int(len(clean_df)),
        "revenue_vnd": total_revenue,
        "revenue_by_customer": by_customer,
    }


if __name__ == "__main__":
    root_dir = Path(__file__).resolve().parent.parent
    result = cleaning_orders(str(root_dir / "db" / "orders.csv"))
    summary = calc_report(result["clean"])
    export_to_files(result["clean"], result["excluded"], summary, output_dir=str(root_dir / "output"))
