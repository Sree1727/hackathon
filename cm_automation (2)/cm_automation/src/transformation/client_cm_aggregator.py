import pandas as pd
import numpy as np


def build_client_cm(final_fact_df: pd.DataFrame) -> pd.DataFrame:
    """
    Builds Client-wise CM table.

    Input:
    - final_fact_df (Employee × Client × Project level)

    Output:
    - Client-wise CM
    """

    # -----------------------------
    # Aggregate at Client level
    # -----------------------------
    client_cm_df = (
        final_fact_df
        .groupby(
            ["client_key", "client"],
            as_index=False
        )
        .agg(
            revenue=("revenue", "sum"),
            cost=("cost", "sum")
        )
    )

    # -----------------------------
    # Finance calculations
    # -----------------------------
    client_cm_df["gross_margin"] = (
        client_cm_df["revenue"] - client_cm_df["cost"]
    )

    client_cm_df["margin_pct"] = np.where(
        client_cm_df["revenue"] != 0,
        client_cm_df["gross_margin"] / client_cm_df["revenue"],
        0
    )

    # -----------------------------
    # Optional: sort by revenue
    # -----------------------------
    client_cm_df = client_cm_df.sort_values(
        by="revenue",
        ascending=False
    )

    return client_cm_df
