import pandas as pd


def build_employee_cm(df: pd.DataFrame) -> pd.DataFrame:
    """
    Builds Employee-wise CM file
    """

    cm_df = (
        df
        .groupby(
            ["employee", "client_key", "client", "service_line"],
            as_index=False
        )
        .agg({
            "revenue": "sum",
            "cost": "sum"
        })
    )

    cm_df["gross_margin"] = cm_df["revenue"] - cm_df["cost"]
    cm_df["margin_pct"] = cm_df.apply(
        lambda x: x["gross_margin"] / x["revenue"] if x["revenue"] != 0 else 0,
        axis=1
    )

    return cm_df
