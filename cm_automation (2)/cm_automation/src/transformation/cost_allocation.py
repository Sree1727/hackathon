import pandas as pd

def allocate_cost(util_df, pay_df):
    # Rename paysheet key to match
    pay_df = pay_df.rename(columns={
        "emp_id": "employee"
    })

    # Join utilization with paysheet
    util_cost_df = util_df.merge(
        pay_df,
        on="employee",
        how="left"
    )

    # Validate salary presence
    missing_salary = util_cost_df[util_cost_df["salary"].isna()]
    if not missing_salary.empty:
        raise ValueError(
            f"Missing salary for employees: "
            f"{missing_salary['employee'].unique()}"
        )

    # Allocate cost proportionately
    util_cost_df["allocated_cost"] = (
        util_cost_df["salary"] * util_cost_df["utilization_pct"]
    )

    return util_cost_df
