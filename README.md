# Student Expense Analyzer

A Python-based application for analyzing personal spending,
identifying expense patterns, and forecasting future expenses.

I developed this project to better understand my spending
habits as a university student while applying my knowledge
of Python, data analysis, machine learning, and API development.

## Features

- Analyze monthly and category-based spending.
- Calculate summary statistics for expenses.
- Generate spending visualizations using Matplotlib.
- Predict total next-month expenses using Linear Regression.
- Forecast category-based expenses using a Decision Tree.
- Access expense data and predictions through a Flask REST API.
- Validate expense records and handle invalid data.
- Perform automated API testing using Pytest.

## Technologies

- Python
- Pandas
- Matplotlib
- Scikit-learn
- Flask
- Pytest
- Jupyter Notebook

## Machine Learning

The project implements two forecasting approaches:

### Monthly Expense Prediction

A Linear Regression model predicts total next-month
expenditure using the previous month's spending.

### Category-Based Expense Prediction

A Decision Tree Regressor forecasts next-month spending
for individual expense categories using:

- Previous month's expenditure
- Three-month rolling average
- One-hot encoded expense categories

Linear Regression and Decision Tree models were compared
for category-based forecasting using a chronological
training and testing split.

The Decision Tree achieved a lower test Mean Absolute
Error (MAE) on the available dataset.

| Model | Test MAE |
|-------|----------|
| Linear Regression | 44.99 |
| Decision Tree | 26.51 |

These results are preliminary because the dataset contains
a limited number of months. Predictions should be treated
as estimates rather than guaranteed future expenses.

## Project Structure

```text
Student-Expense-Analyzer/
├── api.py
├── preprocessing.py
├── prediction.py
├── expenses_ana.py
├── expense_analyzer.ipynb
├── test_api.py
├── expense.csv
├── requirements.txt
└── README.md
```

- `api.py`: Flask API endpoints.
- `preprocessing.py`: Data loading and validation.
- `prediction.py`: Expense forecasting models.
- `expenses_ana.py`: Command-line expense analysis.
- `expense_analyzer.ipynb`: Exploratory data analysis,
  visualizations, and model evaluation.
- `test_api.py`: Automated API tests.
- `expense.csv`: Expense dataset.
- `requirements.txt`: Project dependencies.

## Installation and Usage

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the Flask application:

```bash
python api.py
```

The API will be available locally at:

http://127.0.0.1:5000

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /expenses | Retrieve all expense records |
| GET | /expenses/total | Retrieve total expenditure |
| GET | /expenses/monthly | Retrieve monthly expenditure |
| GET | /expenses/categories | Retrieve category expenditure |
| GET | /expenses/summary | Retrieve summary statistics |
| GET | /expenses/predict | Predict total next-month expenditure |
| GET | /expenses/predict/categories | Predict next-month expenditure by category |

## Dataset Format

The application accepts CSV data with the following columns:

| Date | Category | Description | Amount |
|------|----------|-------------|--------|
| 08-15-2026 | Food | Groceries | 50.00 |
| 08-16-2026 | Transportation | Bus fare | 3.50 |
| 08-17-2026 | Rent | Monthly rent | 600.00 |

Dates should follow the MM-DD-YYYY format.

## Testing

Automated tests cover API responses, response structures,
calculation consistency, and selected error-handling cases.

Run the tests using:

```bash
python -m pytest test_api.py -v
```

## Project Status

The core application, forecasting models, REST API,
and automated tests have been implemented.