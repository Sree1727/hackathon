import pandas as pd

# -----------------------------
# CONFIG
# -----------------------------
MANUAL_FILE = "data/input/Employee wise CM file.csv"
AUTO_FILE = "data/output/project_wise_cm.csv"

OUT_FULL = "data/output/project_cm_reconciliation_full.csv"
OUT_MISMATCH = "data/output/project_cm_mismatch.csv"
OUT_MISSING_AUTO = "data/output/project_cm_missing_in_auto.csv"
OUT_MISSING_MANUAL = "data/output/project_cm_missing_in_manual.csv"

# Tolerances (finance-approved)
CM_INR_TOLERANCE = 1.0        # ₹1
CM_PCT_TOLERANCE = 0.005      # 0.5%

# -----------------------------
# Load files
# -----------------------------
manual_df = pd.read_csv(MANUAL_FILE)
auto_df = pd.read_csv(AUTO_FILE)

# -----------------------------
# Clean column names (CRITICAL)
# -----------------------------
manual_df.columns = manual_df.columns.str.strip()
auto_df.columns = auto_df.columns.str.strip()

print("MANUAL COLUMNS:", manual_df.columns.tolist())
print("AUTO COLUMNS:", auto_df.columns.tolist())

# 🔴 Remove duplicate columns (manual CM % appears twice)
manual_df = manual_df.loc[:, ~manual_df.columns.duplicated()]

# -----------------------------
# Rename manual columns
# -----------------------------
manual_df = manual_df.rename(columns={
    "Client Name": "client",
    "Project Name": "project",
    "Segment": "service_line",
    "Month": "month",
    "Revenue in INR": "revenue",
    "Cost in INR": "cost",
    "CM in INR": "gross_margin",
    "CM %": "margin_pct"
})

# -----------------------------
# Select auto columns
# -----------------------------
auto_df = auto_df[
    [
        "client",
        "project",
        "service_line",
        "month",
        "revenue",
        "cost",
        "gross_margin",
        "margin_pct"
    ]
]

# -----------------------------
# Normalize join keys
# -----------------------------
def normalize(df):
    for col in ["client", "project", "service_line", "month"]:
        if col in df.columns:
            df[col] = (
                df[col]
                .astype(str)
                .str.upper()
                .str.strip()
            )
    return df

manual_df = normalize(manual_df)
auto_df = normalize(auto_df)

# -----------------------------
# Force numeric columns (CRITICAL)
# -----------------------------
for col in ["revenue", "cost", "gross_margin", "margin_pct"]:
    manual_df[col] = pd.to_numeric(manual_df[col], errors="coerce")
    auto_df[col] = pd.to_numeric(auto_df[col], errors="coerce")

# -----------------------------
# Reconciliation merge
# -----------------------------
compare_df = manual_df.merge(
    auto_df,
    on=["client", "project", "service_line", "month"],
    how="outer",
    suffixes=("_manual", "_auto")
)

# -----------------------------
# Difference calculations
# -----------------------------
compare_df["revenue_diff"] = compare_df["revenue_manual"] - compare_df["revenue_auto"]
compare_df["cost_diff"] = compare_df["cost_manual"] - compare_df["cost_auto"]
compare_df["cm_diff"] = compare_df["gross_margin_manual"] - compare_df["gross_margin_auto"]
compare_df["cm_pct_diff"] = compare_df["margin_pct_manual"] - compare_df["margin_pct_auto"]

# -----------------------------
# Status classification
# -----------------------------
compare_df["status"] = "MATCH"

compare_df.loc[
    (compare_df["cm_diff"].abs() > CM_INR_TOLERANCE) |
    (compare_df["cm_pct_diff"].abs() > CM_PCT_TOLERANCE),
    "status"
] = "MISMATCH"

# -----------------------------
# Output files
# -----------------------------
compare_df.to_csv(OUT_FULL, index=False)

compare_df[
    compare_df["status"] == "MISMATCH"
].to_csv(OUT_MISMATCH, index=False)

compare_df[
    compare_df["revenue_auto"].isna()
].to_csv(OUT_MISSING_AUTO, index=False)

compare_df[
    compare_df["revenue_manual"].isna()
].to_csv(OUT_MISSING_MANUAL, index=False)

# -----------------------------
# Summary (console)
# -----------------------------
print("\n✅ Project CM reconciliation completed successfully")
print(f"Total rows: {len(compare_df)}")
print(f"Matched rows: {(compare_df['status'] == 'MATCH').sum()}")
print(f"Mismatched rows: {(compare_df['status'] == 'MISMATCH').sum()}")
print("Outputs written to data/output/")
