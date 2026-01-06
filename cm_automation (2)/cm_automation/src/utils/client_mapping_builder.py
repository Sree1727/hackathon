import pandas as pd

from src.utils.text_normalization import normalize_client_name
from src.utils.fuzzy_matcher import fuzzy_score
from src.utils.llm_matcher import llm_match


UTILIZATION_FILE = "data/input/sample_data.xlsx"
REVENUE_FILE = "data/input/sample_data.xlsx"
OUTPUT_FILE = "config/helper_client_mapping.csv"


def load_clients():
    util_df = pd.read_excel(
        UTILIZATION_FILE,
        sheet_name="Utilization",
        header=1
    )
    rev_df = pd.read_excel(
        REVENUE_FILE,
        sheet_name="Revenue"
    )

    util_clients = util_df["Client"].dropna().unique()
    rev_clients = rev_df["Name of the client"].dropna().unique()

    return util_clients, rev_clients


def build_client_mapping():
    util_clients, rev_clients = load_clients()

    rows = []

    for util_client in util_clients:
        util_norm = normalize_client_name(pd.Series([util_client])).iloc[0]

        best_match = None
        best_score = 0
        match_type = "UNMATCHED"

        for rev_client in rev_clients:
            rev_norm = normalize_client_name(pd.Series([rev_client])).iloc[0]

            # 1️⃣ EXACT MATCH
            if util_norm == rev_norm:
                best_match = rev_client
                match_type = "EXACT"
                best_score = 100
                break

            # 2️⃣ FUZZY MATCH
            score = fuzzy_score(util_norm, rev_norm)
            if score > best_score and score >= 85:
                best_match = rev_client
                best_score = score
                match_type = "PARTIAL"

            # 3️⃣ LLM MATCH
            if score < 85 and llm_match(util_norm, rev_norm):
                best_match = rev_client
                match_type = "LLM_MATCHED"
                best_score = 70

        rows.append({
            "utilization_client_name": util_client,
            "revenue_client_name": best_match,
            "client_key": util_norm.replace(" ", "_"),
            "match_type": match_type,
            "confidence": best_score
        })

    mapping_df = pd.DataFrame(rows)
    mapping_df.to_csv(OUTPUT_FILE, index=False)
    print(f"Client mapping saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    build_client_mapping()
