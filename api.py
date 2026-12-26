from flask import Flask
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor

app = Flask(__name__)

def load_data():
    df = pd.read_csv("expense.csv")
    df["Date"] = pd.to_datetime(df["Date"], format="%m-%d-%Y")

    return df

@app.route("/expenses")
def expenses():
    df = load_data()
    return df.to_dict(orient="records")

@app.route("/expenses/total")
def total_expenses():
    df = load_data()
    total = df["Amount"].sum()
    return {"total": total}

@app.route("/expenses/monthly")
def monthly_expenses():
    df = load_data()
    monthly_totals = df.groupby(df["Date"].dt.to_period("M"))["Amount"].sum()
    monthly_totals.index = monthly_totals.index.astype(str)
    return monthly_totals.to_dict()

def predict_next_month():
    df = load_data()
    df["Month"] = df["Date"].dt.to_period("M")
    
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

@app.route("/expenses/predict")
def predict():
    prediction = predict_next_month()
    return {"predicted_expenses": prediction}

@app.route("/expenses/categories")
def category_expenses():
    df = load_data()
    category_totals = df.groupby("Category")["Amount"].sum()
    return category_totals.to_dict()

@app.route("/expenses/summary")
def expenses_summary():
    df = load_data()

    total = round(df["Amount"].sum(),2)
    average = round(df["Amount"].mean(),2)
    count = len(df)
    minimum = round(df["Amount"].min(),2)
    maximum = round(df["Amount"].max(),2)

    return {"totals": total, "average": average, "count": count, "minimum":minimum,
            "maximum": maximum}

@app.route("/expenses/predict/categories")
def predict_next_month_categories():

    #Preprocessing
    df = load_data()
    df["Month"] = df["Date"].dt.to_period("M")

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
    total_expenditure = float(future_data["Predicted Amount"].sum())

    predictions = future_data.set_index("Category")["Predicted Amount"].to_dict()

    return {"month": str(last_month + 1),
            "predictions": predictions,
            "total_predicted_expense": total_expenditure}

if __name__ == "__main__":
    app.run(debug=True)


