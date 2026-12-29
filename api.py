from flask import Flask
from preprocessing import load_data
from prediction import predict_next_month, predict_next_month_categories

app = Flask(__name__)

@app.route("/expenses")
def expenses():
    df = load_data()
    df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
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

    total = round(float(df["Amount"].sum()),2)
    average = round(float(df["Amount"].mean()),2)
    count = len(df)
    minimum = round(float(df["Amount"].min()),2)
    maximum = round(float(df["Amount"].max()),2)

    return {"totals": total, "average": average, "count": count, "minimum":minimum,
            "maximum": maximum}

@app.route("/expenses/predict/categories")
def predict_categories():
    return predict_next_month_categories()

if __name__ == "__main__":
    app.run(debug=True)


