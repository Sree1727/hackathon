import pandas as pd
from src.utils.text_normalization import normalize_client_name

MAPPING_FILE = "config/helper_client_mapping.csv"


def load_client_mapping():
    mapping = pd.read_csv(MAPPING_FILE)

    # Normalize mapping columns
    mapping["utilization_client_name"] = normalize_client_name(
        mapping["utilization_client_name"]
    )

    mapping["revenue_client_name"] = normalize_client_name(
        mapping["revenue_client_name"]
    )

    # Safety: remove duplicates
    mapping = mapping.drop_duplicates(
        subset=["utilization_client_name", "revenue_client_name", "client_key"]
    )

    return mapping


def map_client_key(df, source: str):
    mapping = load_client_mapping()

    if source == "utilization":
        df = df.merge(
            mapping[["utilization_client_name", "client_key"]],
            left_on="client",
            right_on="utilization_client_name",
            how="left"
        )
        df.drop(columns=["utilization_client_name"], inplace=True)

    elif source == "revenue":
        df = df.merge(
            mapping[["revenue_client_name", "client_key"]],
            left_on="client",
            right_on="revenue_client_name",
            how="left"
        )
        df.drop(columns=["revenue_client_name"], inplace=True)

    else:
        raise ValueError("source must be 'utilization' or 'revenue'")

    return df
