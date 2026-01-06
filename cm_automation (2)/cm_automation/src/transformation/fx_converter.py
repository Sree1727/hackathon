import pandas as pd

FX_FILE = "config/fx_rates.csv"


def load_fx_rates() -> pd.DataFrame:
    """
    Loads FX rates config.
    Expected columns:
    - month
    - fx_rate
    """
    fx_df = pd.read_csv(FX_FILE)

    fx_df["month"] = fx_df["month"].astype(str).str.strip()
    fx_df["fx_rate"] = pd.to_numeric(
        fx_df["fx_rate"], errors="coerce"
    )

    return fx_df


def apply_fx_conversion(df: pd.DataFrame) -> pd.DataFrame:
    """
    Adds USD columns using FX rates.

    REQUIRED input columns:
    - revenue
    - cost
    - gross_margin
    - margin_pct
    - month

    OUTPUT columns added:
    - revenue_usd
    - cost_usd
    - gross_margin_usd
    - margin_pct_usd
    """

    if "month" not in df.columns:
        raise ValueError("❌ month column missing. FX conversion cannot be applied.")

    fx_df = load_fx_rates()

    # -----------------------------
    # Merge FX rate
    # -----------------------------
    df = df.merge(
        fx_df,
        on="month",
        how="left",
        validate="many_to_one"
    )

    # -----------------------------
    # Safety checks
    # -----------------------------
    if df["fx_rate"].isna().any():
        missing_months = df.loc[df["fx_rate"].isna(), "month"].unique()
        raise ValueError(
            f"❌ FX rate missing for months: {list(missing_months)}"
        )

    # -----------------------------
    # INR → USD conversion
    # -----------------------------
    df["revenue_usd"] = df["revenue"] / df["fx_rate"]
    df["cost_usd"] = df["cost"] / df["fx_rate"]
    df["gross_margin_usd"] = df["gross_margin"] / df["fx_rate"]

    # CM % stays same in both currencies
    df["margin_pct_usd"] = df["margin_pct"]

    return df
