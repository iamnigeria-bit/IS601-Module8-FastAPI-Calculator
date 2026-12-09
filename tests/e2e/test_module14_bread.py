from uuid import uuid4

import pytest
from playwright.sync_api import expect

BASE_URL = "http://localhost:8000"
pytestmark = pytest.mark.e2e


def sign_in(page):
    unique = uuid4().hex[:12]
    user = {"username": f"bread_{unique}", "email": f"{unique}@example.com", "password": "SecurePass123!"}
    assert page.request.post(f"{BASE_URL}/register", data=user).status == 201
    assert page.request.post(f"{BASE_URL}/login", data={
        "email": user["email"], "password": user["password"],
    }).status == 200


def test_bread_lifecycle(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)
    expect(page.locator("#bread-tools")).to_be_visible()
    page.fill("#bread-a", "20")
    page.fill("#bread-b", "5")
    page.select_option("#bread-type", "multiply")
    page.click("#bread-save")
    expect(page.locator("#bread-message")).to_contain_text("Result: 100")
    row = page.locator("#bread-history tr")
    expect(row).to_have_count(1)
    expect(row).to_contain_text("100")
    row.get_by_role("button", name="View").click()
    expect(page.locator("#bread-detail")).to_contain_text("100")
    row.get_by_role("button", name="Edit").click()
    expect(page.locator("#bread-save")).to_have_text("Update Calculation")
    page.fill("#bread-a", "50")
    page.fill("#bread-b", "10")
    page.select_option("#bread-type", "divide")
    page.click("#bread-save")
    expect(page.locator("#bread-message")).to_contain_text("Result: 5")
    page.reload()
    expect(row).to_contain_text("50 ÷ 10")
    page.once("dialog", lambda dialog: dialog.accept())
    row.get_by_role("button", name="Delete").click()
    expect(page.locator("#bread-message")).to_have_text("Calculation deleted.")
    expect(row).to_have_count(0)


def test_invalid_operands(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)
    expect(page.locator("#bread-tools")).to_be_visible()
    page.fill("#bread-b", "5")
    page.click("#bread-save")
    expect(page.locator("#bread-message")).to_have_text("Both operands must be numbers.")


def test_division_by_zero(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)
    expect(page.locator("#bread-tools")).to_be_visible()
    page.fill("#bread-a", "10")
    page.fill("#bread-b", "0")
    page.select_option("#bread-type", "divide")
    page.click("#bread-save")
    expect(page.locator("#bread-message")).to_have_text("Cannot divide by zero.")


def test_unauthorized_bread(page, fastapi_server):
    page.context.clear_cookies()
    path = f"{BASE_URL}/calculations"
    payload = {"a": 10, "b": 5, "type": "add"}
    assert page.request.get(path).status == 401
    assert page.request.post(path, data=payload).status == 401
    assert page.request.get(path + "/1").status == 401
    assert page.request.put(path + "/1", data=payload).status == 401
    assert page.request.delete(path + "/1").status == 401


def test_calculation_ownership(page, fastapi_server):
    sign_in(page)
    path = f"{BASE_URL}/calculations"
    payload = {"a": 10, "b": 5, "type": "add"}
    created = page.request.post(path, data=payload)
    assert created.status == 201
    record = created.json()
    endpoint = f"{path}/{record['id']}"
    page.context.clear_cookies()
    sign_in(page)
    browsed = page.request.get(path)
    assert browsed.status == 200
    assert record["id"] not in [item["id"] for item in browsed.json()]
    assert page.request.get(endpoint).status == 404
    assert page.request.put(endpoint, data=payload).status == 404
    assert page.request.delete(endpoint).status == 404


def test_invalid_api_data(page, fastapi_server):
    sign_in(page)
    response = page.request.post(f"{BASE_URL}/calculations", data={"a": "invalid", "b": 0, "type": "divide"})
    assert response.status == 400
