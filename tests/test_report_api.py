from app.services.scheduler_service import SchedulerService


def _setup_user_with_transactions(client, auth_headers):
    headers = auth_headers("report_user@example.com")
    income_cat = client.post(
        "/categories", headers=headers, json={"name": "salary", "type": "INCOME"}
    ).json()
    expense_cat = client.post(
        "/categories", headers=headers, json={"name": "food", "type": "EXPENSE"}
    ).json()

    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": income_cat["uuid"],
            "amount": "2000.00",
            "transaction_date": "2026-01-10",
        },
    )
    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": expense_cat["uuid"],
            "amount": "400.00",
            "transaction_date": "2026-01-15",
        },
    )
    return headers, income_cat, expense_cat


def test_report_summary(client, auth_headers):
    headers, _, _ = _setup_user_with_transactions(client, auth_headers)

    resp = client.get(
        "/reports/summary",
        headers=headers,
        params={"start_date": "2026-01-01", "end_date": "2026-12-31"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_income"] == "2000.00"
    assert body["total_expenses"] == "400.00"
    assert body["net_balance"] == "1600.00"


def test_report_summary_monthly(client, auth_headers):
    headers, _, _ = _setup_user_with_transactions(client, auth_headers)

    resp = client.get(
        "/reports/summary",
        headers=headers,
        params={"period": "monthly"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["period"] == "monthly"


def test_report_summary_invalid_date_range(client, auth_headers):
    headers, _, _ = _setup_user_with_transactions(client, auth_headers)

    resp = client.get(
        "/reports/summary",
        headers=headers,
        params={"start_date": "2026-12-31", "end_date": "2026-01-01"},
    )
    assert resp.status_code == 400


def test_report_csv_download(client, auth_headers):
    headers, _, _ = _setup_user_with_transactions(client, auth_headers)

    resp = client.get(
        "/reports/summary/csv",
        headers=headers,
        params={"period": "monthly"},
    )
    assert resp.status_code == 200
    assert resp.headers["content-type"].startswith("text/csv")


def test_report_schedule(client, auth_headers):
    headers, _, _ = _setup_user_with_transactions(client, auth_headers)

    resp = client.post(
        "/reports/schedule",
        headers=headers,
        json={
            "period": "weekly",
            "recipients": ["user@example.com"],
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["period"] == "weekly"
    assert body["job_id"]


def test_transaction_filter_by_amount_range(client, auth_headers):
    headers = auth_headers("filter_user@example.com")
    cat = client.post(
        "/categories", headers=headers, json={"name": "salary", "type": "INCOME"}
    ).json()
    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "100.00",
            "transaction_date": "2026-01-01",
        },
    )
    client.post(
        "/transactions",
        headers=headers,
        json={
            "category_uuid": cat["uuid"],
            "amount": "500.00",
            "transaction_date": "2026-01-02",
        },
    )
    resp = client.get(
        "/transactions?min_amount=200&max_amount=600", headers=headers
    )
    body = resp.json()
    assert body["total"] == 1
    assert body["items"][0]["amount"] == "500.00"


def test_scheduler_service_lifecycle():
    scheduler = SchedulerService()
    scheduler.start()
    assert scheduler.running is True
    scheduler.shutdown()
    assert scheduler.running is False
