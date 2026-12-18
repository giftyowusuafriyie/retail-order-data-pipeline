from dataclasses import dataclass
import pandas as pd


VALID_STATUSES = {"Completed", "Pending", "Cancelled"}


@dataclass
class TransformResult:
    valid_df: pd.DataFrame
    rejected_df: pd.DataFrame


def transform_orders(raw_df: pd.DataFrame) -> TransformResult:
    """Clean, validate, and split order records into valid and rejected datasets."""
    if raw_df.empty:
        empty_valid = pd.DataFrame(
            columns=[
                "order_id",
                "order_date",
                "customer_name",
                "category",
                "quantity",
                "unit_price",
                "status",
                "line_total",
            ]
        )
        empty_rejected = raw_df.copy()
        empty_rejected["reject_reason"] = pd.Series(dtype="str")
        return TransformResult(valid_df=empty_valid, rejected_df=empty_rejected)

    df = raw_df.copy()

    # Trim whitespace on string fields
    for col in ["order_id", "order_date", "customer_name", "category", "status"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    # Normalize status casing (e.g., "completed" -> "Completed")
    df["status_clean"] = df["status"].str.capitalize()

    # Parse numeric fields
    qty_num = pd.to_numeric(df["quantity"], errors="coerce")
    price_num = pd.to_numeric(df["unit_price"], errors="coerce")

    # Parse dates flexibly into ISO YYYY-MM-DD strings
    parsed_dates = pd.to_datetime(df["order_date"], format="mixed", errors="coerce")

    # Track exact duplicate order_ids (keep first occurrence)
    seen_ids: set[str] = set()
    reasons: list[str] = []

    for idx, row in df.iterrows():
        row_reasons: list[str] = []
        oid = row.get("order_id", "")
        cust = row.get("customer_name", "")
        cat = row.get("category", "")
        status_val = row.get("status_clean", "")
        q = qty_num.loc[idx]
        p = price_num.loc[idx]
        dt = parsed_dates.loc[idx]

        if not oid:
            row_reasons.append("missing_order_id")
        elif oid in seen_ids:
            row_reasons.append("duplicate_order_id")
        else:
            seen_ids.add(oid)

        if pd.isna(dt):
            row_reasons.append("invalid_order_date")

        if not cust:
            row_reasons.append("missing_customer_name")

        if not cat:
            row_reasons.append("missing_category")

        if pd.isna(q) or q <= 0:
            row_reasons.append("invalid_quantity")

        if pd.isna(p) or p < 0:
            row_reasons.append("invalid_unit_price")

        if status_val not in VALID_STATUSES:
            row_reasons.append("invalid_status")

        reasons.append("; ".join(row_reasons))

    df["_reject_reason"] = reasons
    rejected_mask = df["_reject_reason"] != ""

    rejected_df = df[rejected_mask].drop(columns=["status_clean"]).rename(
        columns={"_reject_reason": "reject_reason"}
    ).reset_index(drop=True)

    valid_raw = df[~rejected_mask].copy()
    valid_df = pd.DataFrame(
        {
            "order_id": valid_raw["order_id"],
            "order_date": parsed_dates.loc[valid_raw.index].dt.strftime("%Y-%m-%d"),
            "customer_name": valid_raw["customer_name"],
            "category": valid_raw["category"],
            "quantity": qty_num.loc[valid_raw.index].astype(int),
            "unit_price": price_num.loc[valid_raw.index].round(2),
            "status": valid_raw["status_clean"],
        }
    ).reset_index(drop=True)

    valid_df["line_total"] = (valid_df["quantity"] * valid_df["unit_price"]).round(2)

    return TransformResult(valid_df=valid_df, rejected_df=rejected_df)