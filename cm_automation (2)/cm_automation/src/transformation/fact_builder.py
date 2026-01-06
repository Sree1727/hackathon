import pandas as pd
import numpy as np


def build_fact_table(df: pd.DataFrame) -> pd.DataFrame:
    """
    Builds the final finance fact table at:
    Employee × Client × Project × Month level
    """

    fact_df = df.copy()

    # -----------------------------
    # Rename finance columns
    # -----------------------------
    fact_df = fact_df.rename(columns={
        "allocated_revenue": "revenue",
        "allocated_cost": "cost"
    })

    # Remove duplicated columns (safety)
    fact_df = fact_df.loc[:, ~fact_df.columns.duplicated()]

    # -----------------------------
    # Ensure numeric values
    # -----------------------------
    fact_df["revenue"] = pd.to_numeric(
        fact_df["revenue"], errors="coerce"
    ).fillna(0)

    fact_df["cost"] = pd.to_numeric(
        fact_df["cost"], errors="coerce"
    ).fillna(0)

    # -----------------------------
    # Finance calculations
    # -----------------------------
    fact_df["gross_margin"] = fact_df["revenue"] - fact_df["cost"]

    fact_df["margin_pct"] = np.where(
        fact_df["revenue"] != 0,
        fact_df["gross_margin"] / fact_df["revenue"],
        0
    )

    # -----------------------------
    # 🔴 KEEP MONTH (CRITICAL FIX)
    # -----------------------------
    final_columns = [
        "employee",
        "client",
        "client_key",
        "project",
        "service_line",
        "month",              # ✅ KEEP THIS
        "utilization_pct",
        "revenue",
        "cost",
        "gross_margin",
        "margin_pct"
    ]

    # Keep only existing columns (safe guard)
    final_columns = [c for c in final_columns if c in fact_df.columns]

    return fact_df[final_columns]
