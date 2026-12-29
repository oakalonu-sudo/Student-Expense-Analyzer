from api import app

def test_expenses():
    client = app.test_client()
    response = client.get("/expenses")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, list)
    assert len(data) > 0

def test_total_expenses():
    client = app.test_client()
    response = client.get("/expenses/total")
    assert response.status_code == 200
    data = response.get_json()
    assert "total" in data

def test_monthly_expenses():
    client = app.test_client()
    response = client.get("/expenses/monthly")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, dict)
    assert data != {}

def test_category_expenses():
    client = app.test_client()
    response = client.get("/expenses/monthly")
    assert response.status_code == 200
    data = response.get_json()
    assert isinstance(data, dict)
    assert data != {}

def test_expenses_summary():
    client = app.test_client()
    response = client.get("/expenses/summary")
    assert response.status_code == 200
    data = response.get_json()
    expected = ["total","count","average","minimum","maximum"]
    assert all(key in data for key in expected)

def test_prediction():
    client = app.test_client()
    response = client.get("/expenses/predict")
    assert response.status_code == 200
    data = response.get_json()
    assert "predicted_expenses" in data
    assert isinstance(data["predicted_expenses"], (int, float))

def test_category_prediction():
    client = app.test_client()
    response = client.get("/expenses/predict/categories")
    assert response.status_code == 200
    data = response.get_json()
    expected = ["month", "predictions", "total_predicted_expense"]
    assert all(key in data for key in expected)
    expected_total = round(sum(data["predictions"].values()), 2)
    assert data["total_predicted_expense"] == expected_total

def test_monthly_total_accuracy():
    client = app.test_client()
    response = client.get("/expenses/monthly")
    assert response.status_code == 200
    second_response = client.get("/expenses/total")
    assert second_response.status_code == 200
    data = response.get_json()
    monthly_totals = round(sum(data.values()),2)
    total_data = second_response.get_json()

    assert round(total_data["total"],2) == monthly_totals

def test_missing_file(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    client = app.test_client()
    response = client.get("/expenses")

    assert response.status_code == 404

def test_missing_columns(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    file = tmp_path / "expense.csv"
    file.write_text("Date,Amount\n08-15-2026,50\n")

    client = app.test_client()
    response = client.get("/expenses")

    assert response.status_code == 400

def test_insufficient_history(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    file = tmp_path / "expense.csv"
    file.write_text(
    "Date,Category,Description,Amount\n"
    "08-15-2026,Food,Groceries,50\n")

    client = app.test_client()
    response = client.get("/expenses/predict")
    second_response = client.get("/expenses/predict/categories")
    assert response.status_code == 400
    assert second_response.status_code == 400
