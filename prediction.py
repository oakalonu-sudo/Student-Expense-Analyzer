import pandas as pd
from flask import abort
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
from preprocessing import load_data

def predict_next_month():
    df = load_data()
    df["Month"] = df["Date"].dt.to_period("M")

    if df["Month"].nunique() < 2:
        abort(400, description="Insufficient historical data for prediction")
    
    monthly_data = df.groupby('Month')['Amount'].sum().reset_index().sort_values("Month")

    months = pd.period_range(start=monthly_data["Month"].min(),
                             end=monthly_data["Month"].max(), freq="M")

    monthly_data = monthly_data.set_index("Month").reindex(months).rename_axis("Month").reset_index()

    monthly_data["Amount"] = monthly_data["Amount"].fillna(0)
    
    monthly_data['Previous_Month'] = monthly_data['Amount'].shift(1)

    monthly_data = monthly_data.dropna()

    x = monthly_data[['Previous_Month']]
    y = monthly_data['Amount']

    model = LinearRegression()
    model.fit(x, y)

    latest_amount = monthly_data['Amount'].iloc[-1]
    x_future = pd.DataFrame({"Previous_Month" : [latest_amount]})

    prediction = model.predict(x_future)

    return round(float(prediction[0]), 2)

def predict_next_month_categories():

    #Preprocessing
    df = load_data()
    df["Month"] = df["Date"].dt.to_period("M")
    if df["Month"].nunique() < 2:
            abort(400, description="Insufficient historical data for prediction")

    category_data = (
    df.groupby(["Month", "Category"])["Amount"]
      .sum().reset_index().sort_values(["Month", "Category"])
    )

    months = pd.period_range(start=df["Month"].min(),end=df["Month"].max(),freq="M")
    categories = category_data["Category"].unique()

    all_combinations = pd.MultiIndex.from_product(
    [months,categories],
    names=["Month","Category"]
    )

    category_monthly = category_data.set_index(["Month","Category"]).reindex(all_combinations).reset_index()

    category_monthly["Amount"] = category_monthly["Amount"].fillna(0)

    category_monthly = category_monthly.sort_values(["Month", "Category"]).reset_index(drop=True)

    category_monthly["Previous_Month"] = category_monthly.groupby("Category")["Amount"].shift(1)

    category_monthly["Rolling_Average_3"] = (category_monthly.groupby("Category")["Amount"]
                                             .transform(lambda s: s.shift(1).rolling(window=3, min_periods=1).mean()))

    full_history = category_monthly.copy()

    category_monthly = category_monthly.dropna(subset=["Previous_Month"]).reset_index(drop=True)

    #Fitting model
    category_encoded = pd.get_dummies(category_monthly["Category"], dtype=int)

    x_cat = pd.concat([category_monthly[["Previous_Month", "Rolling_Average_3"]],category_encoded],axis=1)

    y_cat = category_monthly["Amount"]

    category_model = DecisionTreeRegressor(max_depth=3, random_state=42)

    category_model.fit(x_cat, y_cat)

    last_month = full_history["Month"].max()
    third_last = last_month-2

    last_three_months = full_history[full_history["Month"] >= third_last]

    three_monthly = last_three_months.groupby("Category")["Amount"].mean()

    previous_monthly = full_history[full_history["Month"] == last_month][["Category","Amount"]]

    previous_monthly = previous_monthly.rename(columns={"Amount": "Previous_Month"})

    three_monthly = three_monthly.reset_index().rename(columns={"Amount": "Rolling_Average_3"})

    future_data = three_monthly.merge(previous_monthly,on="Category")

    future_categories = pd.get_dummies(future_data["Category"], dtype=int)

    x_future = pd.concat([future_data[["Previous_Month", "Rolling_Average_3"]],future_categories],axis=1)

    x_future = x_future[x_cat.columns]

    prediction = category_model.predict(x_future)
    future_data["Predicted Amount"] = prediction.round(2)
    total_expenditure = round(float(future_data["Predicted Amount"].sum()),2)

    predictions = future_data.set_index("Category")["Predicted Amount"].to_dict()

    return {"month": str(last_month + 1),
            "predictions": predictions,
            "total_predicted_expense": total_expenditure}
