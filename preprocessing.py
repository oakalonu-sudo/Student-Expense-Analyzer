import pandas as pd
from flask import abort


def load_data():

    try:
        df = pd.read_csv("expense.csv")
    except FileNotFoundError:
        abort(404, description="Expense file not found")
    except pd.errors.EmptyDataError:
        abort(400, description="Empty file")

    required_columns = ["Date", "Category", "Description", "Amount"]

    if not all(column in df.columns for column in required_columns):
        abort(400, description="Missing required columns")

    if df.empty:
            abort(400, description="No expense records found")

    df["Date"] = pd.to_datetime(df["Date"], format="%m-%d-%Y", errors="coerce")

    if df["Date"].isna().any():
        abort(400, description="Invalid or missing dates")

    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    if df["Amount"].isna().any():
        abort(400, description="Invalid or missing expense amounts")

    df["Category"] = df["Category"].astype("string").str.strip()

    if df["Category"].isna().any() or (df["Category"].str.strip()=="").any():
        abort(400, description="Invalid category records")

    return df