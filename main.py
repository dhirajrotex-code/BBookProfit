# import streamlit as st
# import pandas as pd
#
# st.set_page_config(page_title="MT5 Equity Comparison Tool", layout="wide")
#
# st.title("MT5 Account-wise Equity Comparison Report")
#
# st.write("Upload two MT5 summary reports (previous day and latest day). The tool will calculate account-wise equity difference.")
#
# prev_file = st.file_uploader("Upload Previous Day Summary", type=["xlsx"], key="prev")
# latest_file = st.file_uploader("Upload Latest Day Summary", type=["xlsx"], key="latest")
#
# if prev_file and latest_file:
#
#     df_prev = pd.read_excel(prev_file)
#     df_latest = pd.read_excel(latest_file)
#
#
#
#     df_prev.columns = df_prev.columns.str.strip()
#     df_latest.columns = df_latest.columns.str.strip()
#
#     numeric_cols = ["Deposit", "Withdraw", "Cur. Equity"]
#
#     for col in numeric_cols:
#         if col in df_prev.columns:
#             df_prev[col] = pd.to_numeric(df_prev[col], errors="coerce").fillna(0)
#         if col in df_latest.columns:
#             df_latest[col] = pd.to_numeric(df_latest[col], errors="coerce").fillna(0)
#
#     df_latest["exact_opening_equity"] = (
#         df_latest["Cur. Equity"] + df_latest["Withdraw"] - df_latest["Deposit"]
#     )
#
#     merged = pd.merge(
#         df_prev[["Login", "Cur. Equity"]],
#         df_latest[["Login", "exact_opening_equity"]],
#         on="Login",
#         how="outer"
#     )
#
#     merged = merged.fillna(0)
#
#     merged["Equity_Difference"] = merged["Cur. Equity"] - merged["exact_opening_equity"]
#
#     merged.rename(columns={
#         "Cur. Equity": "Prev_Day_Cur_Equity"
#     }, inplace=True)
#
#     st.subheader("Account-wise Equity Comparison")
#     st.dataframe(merged, use_container_width=True)
#
#     csv = merged.to_csv(index=False).encode("utf-8")
#
#     st.download_button(
#         label="Download Report as CSV",
#         data=csv,
#         file_name="equity_comparison_report.csv",
#         mime="text/csv"
#     )
#
# else:
#     st.info("Please upload both summary files to generate the report.")


import streamlit as st
import pandas as pd

st.set_page_config(page_title="MT5 Equity Comparison Tool", layout="wide")

st.title("MT5 Account-wise Equity Comparison Report")

st.write("""
Upload two MT5 Summary Reports.

Formula used:

exact_opening_equity = Cur_Equity + Withdraw - Deposit

Equity_Difference = Previous_Day_Cur_Equity - exact_opening_equity
""")


# -----------------------------
# Function to load MT5 report
# -----------------------------
def load_mt5_report(file):

    raw_df = pd.read_excel(file, header=None)

    header_row = None

    for i in range(len(raw_df)):
        row_values = raw_df.iloc[i].astype(str).str.strip().tolist()

        if "Login" in row_values:
            header_row = i
            break

    if header_row is None:
        st.error("Login column not found in uploaded file.")
        st.stop()

    df = pd.read_excel(file, header=header_row)

    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.replace(" ", "_")
        .str.replace(".", "", regex=False)
    )

    return df


# -----------------------------
# Upload files
# -----------------------------
prev_file = st.file_uploader("Upload Previous Day Summary", type=["xlsx"])
latest_file = st.file_uploader("Upload Latest Day Summary", type=["xlsx"])


# -----------------------------
# Login Filter
# -----------------------------
st.subheader("Login Filter")

filter_option = st.radio(
    "Select Login Calculation Mode",
    ["All Logins", "Specified Logins"]
)

specified_logins = []

if filter_option == "Specified Logins":
    login_input = st.text_area(
        "Enter Login IDs (comma separated)",
        placeholder="Example: 12345, 45678, 98765"
    )

    if login_input:
        specified_logins = [int(x.strip()) for x in login_input.split(",") if x.strip().isdigit()]


if prev_file and latest_file:

    df_prev = load_mt5_report(prev_file)
    df_latest = load_mt5_report(latest_file)

    required_columns = ["Login", "Deposit", "Withdraw", "Cur_Equity"]

    for col in required_columns:
        if col not in df_latest.columns:
            st.error(f"Column '{col}' missing in latest file.")
            st.stop()

    if "Login" not in df_prev.columns or "Cur_Equity" not in df_prev.columns:
        st.error("Previous file must contain 'Login' and 'Cur_Equity'.")
        st.stop()

    # Convert numeric columns
    numeric_cols = ["Deposit", "Withdraw", "Cur_Equity"]

    for col in numeric_cols:

        if col in df_prev.columns:
            df_prev[col] = pd.to_numeric(df_prev[col], errors="coerce").fillna(0)

        if col in df_latest.columns:
            df_latest[col] = pd.to_numeric(df_latest[col], errors="coerce").fillna(0)

    # -----------------------------
    # Apply login filter
    # -----------------------------
    if filter_option == "Specified Logins" and specified_logins:

        df_prev = df_prev[df_prev["Login"].isin(specified_logins)]
        df_latest = df_latest[df_latest["Login"].isin(specified_logins)]

    # -----------------------------
    # Calculate exact opening equity
    # -----------------------------
    df_latest["exact_opening_equity"] = (
        df_latest["Cur_Equity"] + df_latest["Withdraw"] - df_latest["Deposit"]
    )

    # -----------------------------
    # Merge reports
    # -----------------------------
    merged = pd.merge(
        df_prev[["Login", "Cur_Equity"]],
        df_latest[["Login", "exact_opening_equity"]],
        on="Login",
        how="outer"
    )

    merged = merged.fillna(0)

    # -----------------------------
    # Calculate difference
    # -----------------------------
    merged["Equity_Difference"] = (
        merged["Cur_Equity"] - merged["exact_opening_equity"]
    )

    merged.rename(
        columns={"Cur_Equity": "Prev_Day_Cur_Equity"},
        inplace=True
    )

    # -----------------------------
    # Display results
    # -----------------------------
    st.subheader("Account-wise Equity Comparison")

    st.dataframe(merged, use_container_width=True)

    # -----------------------------
    # Summary Metrics
    # -----------------------------
    st.subheader("Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Accounts", len(merged))

    col2.metric(
        "Total Equity Difference",
        round(merged["Equity_Difference"].sum(), 2)
    )

    col3.metric(
        "Accounts With Difference",
        (merged["Equity_Difference"] != 0).sum()
    )

    # -----------------------------
    # Download report
    # -----------------------------
    csv = merged.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Report",
        data=csv,
        file_name="mt5_equity_comparison_report.csv",
        mime="text/csv"
    )

else:
    st.info("Upload both MT5 Summary files to generate report.")