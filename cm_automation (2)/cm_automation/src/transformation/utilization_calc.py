import pandas as pd
from src.utils.text_normalization import normalize_client_name
from src.utils.client_mapping_loader import map_client_key
from config.run_config import RUN_MONTH


def prepare_utilization(util_df: pd.DataFrame) -> pd.DataFrame:
    """
    Prepares utilization data with all business dimensions required
    for CM calculation and reporting.
    """

    # -----------------------------
    # Normalize column names
    # -----------------------------
    util_df.columns = (
        util_df.columns
        .astype(str)
        .str.strip()
        .str.lower()
    )

    # -----------------------------
    # Rename to standard names
    # -----------------------------
    util_df = util_df.rename(columns={
        "emp_id": "employee",
        "client": "client",
        "project_name": "project",
        "project_code": "project_code",
        "p_code": "p_code",
        "billing_type": "billing_type",
        "onsiteoffshore": "onsite_offshore",
        "onsite_offshore": "onsite_offshore",
        "segment": "segment",
        "sl_regrouped": "service_line",
        "allocation": "utilization_pct"
    })

    # -----------------------------
    # Core fields
    # -----------------------------
    util_df["employee"] = util_df["employee"].astype(str).str.strip()

    util_df["utilization_pct"] = pd.to_numeric(
        util_df["utilization_pct"],
        errors="coerce"
    ).fillna(0)

    # -----------------------------
    # Defaults for optional fields
    # -----------------------------
    util_df["billing_type"] = util_df.get("billing_type", "UNKNOWN")
    util_df["segment"] = util_df.get("segment", "UNKNOWN")
    util_df["onsite_offshore"] = util_df.get("onsite_offshore", "UNKNOWN")
    util_df["p_code"] = util_df.get("p_code", "UNKNOWN")
    util_df["project_code"] = util_df.get("project_code", "UNKNOWN")
    util_df["project"] = util_df.get("project", "UNKNOWN")
    util_df["service_line"] = util_df.get("service_line", "UNKNOWN")

    # -----------------------------
    # Normalize & map client
    # -----------------------------
    util_df["client"] = normalize_client_name(util_df["client"])
    util_df = map_client_key(util_df, source="utilization")

    # -----------------------------
    # Add Month (ONLY HERE)
    # -----------------------------
    util_df["month"] = RUN_MONTH

    # -----------------------------
    # Final aligned structure
    # -----------------------------
    final_columns = [
        "employee",
        "client",
        "client_key",
        "p_code",
        "project_code",
        "project",
        "billing_type",
        "segment",
        "onsite_offshore",
        "service_line",
        "utilization_pct",
        "month"
    ]

    return util_df[final_columns]
