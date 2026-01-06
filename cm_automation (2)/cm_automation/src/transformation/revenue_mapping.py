import pandas as pd
from src.utils.text_normalization import normalize_client_name
from src.utils.client_mapping_loader import map_client_key

# -----------------------------
# CONFIG
# -----------------------------
DEFAULT_MONTH = "25-Aug"   # 🔴 Single source of truth for now


def prepare_revenue(rev_df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepares revenue data at:
    employee × client_key × month level

    Output columns:
    - employee
    - client_key
    - month
    - revenue
    """

    # -----------------------------
    # Rename columns
    # -----------------------------
    rev_df = rev_df.rename(columns={
        "empid": "employee",
        "name_of_the_client": "client",
        "total_in_inr": "revenue"
    })

    # -----------------------------
    # Clean & normalize
    # -----------------------------
    rev_df["employee"] = rev_df["employee"].astype(str).str.strip()
    rev_df["client"] = normalize_client_name(rev_df["client"])

    rev_df["revenue"] = pd.to_numeric(
        rev_df["revenue"],
        errors="coerce"
    ).fillna(0)

    # -----------------------------
    # Month (TEMP – later derive from file/date)
    # -----------------------------
    rev_df["month"] = DEFAULT_MONTH

    # -----------------------------
    # Map client_key (CRITICAL STEP)
    # -----------------------------
    rev_df = map_client_key(
        rev_df,
        source="revenue"
    )

    # -----------------------------
    # Aggregate AFTER mapping
    # -----------------------------
    rev_df = (
        rev_df
        .groupby(
            ["employee", "client_key", "month"],
            as_index=False
        )
        .agg(
            revenue=("revenue", "sum")
        )
    )

    return rev_df


def map_revenue(util_cost_df: pd.DataFrame, rev_df: pd.DataFrame) -> pd.DataFrame:
    """
    Maps revenue to utilization-cost data.

    Revenue month is the source of truth.
    """

    merged = util_cost_df.merge(
        rev_df,
        on=["employee", "client_key"],
        how="left",
        suffixes=("", "_rev")   # 👈 explicit
    )

    # -----------------------------
    # Safety checks
    # -----------------------------
    if "employee" not in merged.columns:
        raise ValueError("❌ employee column lost in map_revenue()")

    if "client_key" not in merged.columns:
        raise ValueError("❌ client_key column lost in map_revenue()")

    # -----------------------------
    # Revenue handling
    # -----------------------------
    merged["revenue"] = merged["revenue"].fillna(0)

    # -----------------------------
    # 🔴 Month handling (CRITICAL FIX)
    # -----------------------------
    if "month_rev" in merged.columns:
        merged["month"] = merged["month_rev"].fillna(DEFAULT_MONTH)
        merged.drop(columns=["month_rev"], inplace=True)
    else:
        merged["month"] = DEFAULT_MONTH

    # -----------------------------
    # Allocate revenue by utilization
    # -----------------------------
    merged["allocated_revenue"] = (
        merged["revenue"] * merged["utilization_pct"]
    )

    return merged

