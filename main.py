# import streamlit as st
# import pandas as pd

# # st.set_page_config(page_title="MT5 Equity Comparison Tool", layout="wide")

# st.title("Calculate BBook Profit")

# st.write("""
# Upload two MT5 Summary Reports.

# Formula used:

# exact_opening_equity = Cur_Equity + Withdraw - Deposit

# Equity_Difference = Previous_Day_Cur_Equity - exact_opening_equity
# """)


# # -----------------------------
# # Function to load MT5 report
# # -----------------------------
# def load_mt5_report(file):

#     raw_df = pd.read_excel(file, header=None)

#     header_row = None

#     for i in range(len(raw_df)):
#         row_values = raw_df.iloc[i].astype(str).str.strip().tolist()

#         if "Login" in row_values:
#             header_row = i
#             break

#     if header_row is None:
#         st.error("Login column not found in uploaded file.")
#         st.stop()

#     df = pd.read_excel(file, header=header_row)

#     df.columns = (
#         df.columns.astype(str)
#         .str.strip()
#         .str.replace(" ", "_")
#         .str.replace(".", "", regex=False)
#     )

#     return df


# # -----------------------------
# # Upload files
# # -----------------------------
# prev_file = st.file_uploader("Upload Previous Day Summary", type=["xlsx"])
# latest_file = st.file_uploader("Upload Latest Day Summary", type=["xlsx"])


# # -----------------------------
# # Login Filter
# # -----------------------------
# st.subheader("Login Filter")

# filter_option = st.radio(
#     "Select Login Calculation Mode",
#     ["All Logins", "Specified Logins"]
# )

# specified_logins = []

# if filter_option == "Specified Logins":
#     login_input = st.text_area(
#         "Enter Login IDs (comma separated)",
#         placeholder="Example: 12345, 45678, 98765"
#     )

#     if login_input:
#         specified_logins = [int(x.strip()) for x in login_input.split(",") if x.strip().isdigit()]


# if prev_file and latest_file:

#     df_prev = load_mt5_report(prev_file)
#     df_latest = load_mt5_report(latest_file)

#     required_columns = ["Login", "Deposit", "Withdraw", "Cur_Equity"]

#     for col in required_columns:
#         if col not in df_latest.columns:
#             st.error(f"Column '{col}' missing in latest file.")
#             st.stop()

#     if "Login" not in df_prev.columns or "Cur_Equity" not in df_prev.columns:
#         st.error("Previous file must contain 'Login' and 'Cur_Equity'.")
#         st.stop()

#     # Convert numeric columns
#     numeric_cols = ["Deposit", "Withdraw", "Cur_Equity"]

#     for col in numeric_cols:

#         if col in df_prev.columns:
#             df_prev[col] = pd.to_numeric(df_prev[col], errors="coerce").fillna(0)

#         if col in df_latest.columns:
#             df_latest[col] = pd.to_numeric(df_latest[col], errors="coerce").fillna(0)

#     # -----------------------------
#     # Apply login filter
#     # -----------------------------
#     if filter_option == "Specified Logins" and specified_logins:

#         df_prev = df_prev[df_prev["Login"].isin(specified_logins)]
#         df_latest = df_latest[df_latest["Login"].isin(specified_logins)]

#     # -----------------------------
#     # Calculate exact opening equity
#     # -----------------------------
#     df_latest["exact_opening_equity"] = (
#         df_latest["Cur_Equity"] + df_latest["Withdraw"] - df_latest["Deposit"]
#     )

#     # -----------------------------
#     # Merge reports
#     # -----------------------------
#     merged = pd.merge(
#         df_prev[["Login", "Cur_Equity"]],
#         df_latest[["Login", "exact_opening_equity"]],
#         on="Login",
#         how="outer"
#     )

#     merged = merged.fillna(0)

#     # -----------------------------
#     # Calculate difference
#     # -----------------------------
#     merged["Equity_Difference"] = (
#         merged["Cur_Equity"] - merged["exact_opening_equity"]
#     )

#     merged.rename(
#         columns={"Cur_Equity": "Prev_Day_Cur_Equity"},
#         inplace=True
#     )

#     # -----------------------------
#     # Display results
#     # -----------------------------
#     st.subheader("Account-wise Equity Comparison")

#     st.dataframe(merged, use_container_width=True)

#     # -----------------------------
#     # Summary Metrics
#     # -----------------------------
#     st.subheader("Summary")

#     col1, col2, col3 = st.columns(3)

#     col1.metric("Total Accounts", len(merged))

#     col2.metric(
#         "Total Equity Difference",
#         round(merged["Equity_Difference"].sum(), 2)
#     )

#     col3.metric(
#         "Accounts With Difference",
#         (merged["Equity_Difference"] != 0).sum()
#     )

#     # -----------------------------
#     # Download report
#     # -----------------------------
#     csv = merged.to_csv(index=False).encode("utf-8")

#     st.download_button(
#         label="Download Report",
#         data=csv,
#         file_name="mt5_equity_comparison_report.csv",
#         mime="text/csv"
#     )

# else:

#     st.info("Upload both MT5 Summary files to generate report.")




import streamlit as st
import numpy as np
import pandas as pd
from io import BytesIO

st.set_page_config(
    page_title="MT5 Equity Comparison Tool",
    layout="wide"
)

st.title("MT5 Daily Equity Comparison Tool")


# ==========================
# Report Loader
# ==========================

def load_report(file):

    df = pd.read_excel(file, skiprows=2)

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    rename_map = {
        "floating_p/l": "floating_pl",
        "p/l": "profit"
    }

    df = df.rename(columns=rename_map)

    numeric_cols = [
        "deposit",
        "credit",
        "commission",
        "swap",
        "profit",
        "interest",
        "balance",
        "floating_pl",
        "equity"
    ]

    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    df["login"] = pd.to_numeric(df["login"], errors="coerce")
    df = df.dropna(subset=["login"])
    df["login"] = df["login"].astype(int)

    return df


# ==========================
# Calculation Logic
# ==========================

def perform_calculation(today_df, prev_df):

    prev_equity = prev_df[["login", "equity"]].copy()
    prev_equity = prev_equity.rename(columns={"equity": "previous_day_equity"})

    df = today_df.merge(prev_equity, on="login", how="left")

    df["previous_day_equity"] = df["previous_day_equity"].fillna(0)

    # exact_opening_equity = Equity - Deposit
    df["exact_opening_equity"] = df["equity"] - df["deposit"]

    prev = df["previous_day_equity"]
    exact = df["exact_opening_equity"]


    same_sign = np.sign(prev) == np.sign(exact)

    df["equity_difference"] = np.where(
        same_sign,
        exact - prev,
        np.sign(np.abs(exact) - np.abs(prev)) * np.abs(np.abs(exact) - np.abs(prev))
    )

    return df


# ==========================
# Excel Export
# ==========================

def generate_excel(df):

    output = BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:

        df.to_excel(writer, sheet_name="Account_Comparison", index=False)

    return output.getvalue()


# ==========================
# Upload Section
# ==========================

st.header("Upload Reports")

col1, col2 = st.columns(2)

with col1:
    today_file = st.file_uploader(
        "Upload TODAY Segregated Report",
        type=["xlsx"]
    )

with col2:
    prev_file = st.file_uploader(
        "Upload PREVIOUS DAY Segregated Report",
        type=["xlsx"]
    )

# ==========================
# Login Filter
# ==========================

st.header("Login Filter")

filter_mode = st.radio(
    "Select Calculation Mode",
    ["All Accounts", "Specified Accounts"]
)

specified_logins = []

if filter_mode == "Specified Accounts":

    login_text = st.text_area(
        "Enter Login IDs (comma separated)",
        placeholder="Example: 10001,10002,10005"
    )

    if login_text:
        specified_logins = [
            int(x.strip())
            for x in login_text.split(",")
            if x.strip().isdigit()
        ]



# ==========================
# Processing
# ==========================

if today_file and prev_file:

    try:

        today_df = load_report(today_file)
        prev_df = load_report(prev_file)

        # ==========================
        # Apply Login Filter
        # ==========================

        if filter_mode == "Specified Accounts":

            if not specified_logins:
                st.warning("Please enter login IDs.")
                st.stop()

            today_df = today_df[today_df["login"].isin(specified_logins)]
            prev_df = prev_df[prev_df["login"].isin(specified_logins)]

        result_df = perform_calculation(today_df, prev_df)

        st.success(f"Processed {len(result_df)} accounts")

        st.subheader("Account Wise Calculation")

        st.dataframe(result_df, use_container_width=True)

        # Metrics

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Accounts",
            len(result_df)
        )

        col2.metric(
            "Total Equity Difference",
            f"{result_df['equity_difference'].sum():,.2f}"
        )

        col3.metric(
            "Total Exact Opening Equity",
            f"{result_df['exact_opening_equity'].sum():,.2f}"
        )

        # Excel Export

        excel_data = generate_excel(result_df)

        st.download_button(
            "Download Excel Report",
            data=excel_data,
            file_name="equity_difference_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )

    except Exception as e:

        st.error(str(e))
