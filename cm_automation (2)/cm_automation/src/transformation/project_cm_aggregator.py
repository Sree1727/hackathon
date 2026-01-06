import pandas as pd
import numpy as np


def build_project_cm(df: pd.DataFrame) -> pd.DataFrame:
    """
    Builds Project-wise CM from final fact table.

    Grain:
    Client × Project × Service Line × Month
    """

    # -----------------------------
    # Safety checks
    # -----------------------------
    required_cols = [
        "client_key",
        "client",
        "project",
        "service_line",
        "month",
        "revenue",
        "cost",
        "gross_margin",
    ]

    missing = [c for c in required_cols if c not in df.columns]
    if missing:
        raise ValueError(f"❌ Missing columns for Project CM: {missing}")

    # -----------------------------
    # Aggregate
    # -----------------------------
    project_cm_df = (
        df.groupby(
            [
                "client_key",
                "client",
                "project",
                "service_line",
                "month",
            ],
            as_index=False,
        )
        .agg(
            {
                "revenue": "sum",
                "cost": "sum",
                "gross_margin": "sum",
            }
        )
    )

    # -----------------------------
    # CM %
    # -----------------------------
    project_cm_df["margin_pct"] = np.where(
        project_cm_df["revenue"] != 0,
        project_cm_df["gross_margin"] / project_cm_df["revenue"],
        0,
    )

    return project_cm_df
