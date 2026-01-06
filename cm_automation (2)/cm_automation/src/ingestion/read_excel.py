import pandas as pd
import os

from src.transformation.fx_converter import apply_fx_conversion

# -----------------------------
# CONFIG
# -----------------------------
RUN_MONTH = "25-Aug"   # 🔴 Single source of truth

# -----------------------------
# Helpers
# -----------------------------
def clean_columns(df):
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace(r"[^\w]", "", regex=True)
    )
    return df


# -----------------------------
# Ensure output directory exists
# -----------------------------
os.makedirs("data/output", exist_ok=True)


# -----------------------------
# Read input files
# -----------------------------
file_path = "data/input/sample_data.xlsx"

util_df = pd.read_excel(file_path, sheet_name="Utilization", header=1)
rev_df  = pd.read_excel(file_path, sheet_name="Revenue")
pay_df  = pd.read_excel(file_path, sheet_name="Paysheet")

print(util_df.head())
print(rev_df.head())
print(pay_df.head())


# -----------------------------
# Clean column names
# -----------------------------
util_df = clean_columns(util_df)
rev_df  = clean_columns(rev_df)
pay_df  = clean_columns(pay_df)

print("Util columns:", util_df.columns.tolist())
print("Rev columns:", rev_df.columns.tolist())
print("Pay columns:", pay_df.columns.tolist())


# -----------------------------
# Import transformation modules
# -----------------------------
from src.transformation.utilization_calc import prepare_utilization
from src.transformation.cost_allocation import allocate_cost
from src.transformation.revenue_mapping import prepare_revenue, map_revenue
from src.transformation.fact_builder import build_fact_table
from src.transformation.cm_aggregator import build_employee_cm
from src.transformation.client_cm_aggregator import build_client_cm
from src.transformation.project_cm_aggregator import build_project_cm


# ============================================================
# 1. PREPARE UTILIZATION
# ============================================================
util_df = prepare_utilization(util_df)

print("\nUTIL PREPARED SAMPLE:")
print(
    util_df[
        [
            "employee",
            "client",
            "client_key",
            "project",
            "service_line",
            "utilization_pct",
            "month",
        ]
    ].head()
)


# ============================================================
# 2. PREPARE REVENUE
# ============================================================
rev_df = prepare_revenue(rev_df)

print("\nREV PREPARED SAMPLE:")
print(rev_df.head())


# ============================================================
# 3. ALLOCATE COST
# ============================================================
util_cost_df = allocate_cost(util_df, pay_df)

print("\nCOST ALLOCATION SAMPLE:")
print(
    util_cost_df[
        [
            "employee",
            "client",
            "client_key",
            "utilization_pct",
            "salary",
            "allocated_cost",
            "month",
        ]
    ].head()
)


# ============================================================
# 4. MAP REVENUE
# ============================================================
fact_intermediate_df = map_revenue(util_cost_df, rev_df)

print("\nREVENUE MAPPED SAMPLE:")
print(
    fact_intermediate_df[
        [
            "employee",
            "client_key",
            "client",
            "utilization_pct",
            "allocated_cost",
            "allocated_revenue",
            "month",
        ]
    ].head()
)


# ============================================================
# 5. BUILD FACT TABLE (🔴 GOLD DATASET)
# ============================================================
final_fact_df = build_fact_table(fact_intermediate_df)


# ============================================================
# 6. APPLY FX CONVERSION
# ============================================================
final_fact_df = apply_fx_conversion(final_fact_df)

print("\nFINAL FACT TABLE SAMPLE:")
print(final_fact_df.head())
print(final_fact_df.info())


# ============================================================
# 🔴 SAVE FINAL FACT TABLE (IMPORTANT)
# ============================================================
final_fact_df.to_csv(
    "data/output/final_fact_table.csv",
    index=False
)

print("✅ Final fact table saved at data/output/final_fact_table.csv")


# ============================================================
# 7. DATA QUALITY CHECK
# ============================================================
unmatched = final_fact_df[final_fact_df["client_key"].isna()]

if not unmatched.empty:
    unmatched.to_csv(
        "data/output/unmatched_clients.csv",
        index=False
    )
    print(
        f"\n⚠️ {len(unmatched)} rows have unmatched client_key. "
        "See data/output/unmatched_clients.csv"
    )
else:
    print("\n✅ All rows successfully mapped to client_key")


# ============================================================
# 8. EMPLOYEE-WISE CM
# ============================================================
employee_cm_df = build_employee_cm(final_fact_df)
employee_cm_df.to_csv(
    "data/output/employee_wise_cm.csv",
    index=False
)
print("🎉 Employee-wise CM generated")


# ============================================================
# 9. CLIENT-WISE CM
# ============================================================
client_cm_df = build_client_cm(final_fact_df)
client_cm_df.to_csv(
    "data/output/client_wise_cm.csv",
    index=False
)
print("🎉 Client-wise CM generated")


# ============================================================
# 10. PROJECT-WISE CM (MANUAL FORMAT MATCH)
# ============================================================
project_cm_df = build_project_cm(final_fact_df)
project_cm_df.to_csv(
    "data/output/project_wise_cm.csv",
    index=False
)
print("🎉 Project-wise CM generated")
