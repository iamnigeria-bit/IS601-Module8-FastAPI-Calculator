from uuid import uuid4

import pytest
from playwright.sync_api import expect

BASE_URL = "http://localhost:8000"
pytestmark = pytest.mark.e2e


def sign_in(page):
    unique = uuid4().hex[:12]
    user = {
        "username": f"analytics_{unique}",
        "email": f"{unique}@example.com",
        "password": "SecurePass123!",
    }

    assert page.request.post(
        f"{BASE_URL}/register",
        data=user,
    ).status == 201

    assert page.request.post(
        f"{BASE_URL}/login",
        data={
            "email": user["email"],
            "password": user["password"],
        },
    ).status == 200


def save_calculation(page, a, b, operation):
    save = page.locator("#bread-save")
    expect(save).to_be_enabled()

    page.fill("#bread-a", str(a))
    page.fill("#bread-b", str(b))
    page.select_option("#bread-type", operation)

    with page.expect_response(
        lambda response:
            response.url.endswith("/calculations")
            and response.request.method == "POST"
    ) as response_info:
        save.click()

    assert response_info.value.status == 201

    expect(save).to_be_enabled()
    expect(page.locator("#bread-message")).to_contain_text(
        "Calculation saved."
    )



def test_analytics_dashboard(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)

    expect(page.locator("#analytics-panel")).to_be_visible()
    expect(page.locator("#analytics-status")).to_have_text(
        "Analytics updated."
    )

    save_calculation(page, 20, 10, "add")
    save_calculation(page, 5, 5, "add")
    save_calculation(page, 10, 5, "multiply")

    expect(page.locator("#analytics-total")).to_have_text("3")
    expect(page.locator("#analytics-result")).to_have_text("30")
    expect(page.locator("#analytics-operand")).to_have_text("9.17")
    expect(page.locator("#analytics-favorite")).to_have_text(
        "Addition"
    )

    expect(page.locator("#analytics-recent")).to_contain_text(
        "10 × 5 = 50"
    )


def test_analytics_filter(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)

    expect(page.locator("#analytics-panel")).to_be_visible()

    save_calculation(page, 20, 10, "add")
    save_calculation(page, 10, 5, "multiply")

    page.select_option("#analytics-filter", "multiply")

    expect(page.locator("#analytics-total")).to_have_text("1")
    expect(page.locator("#analytics-result")).to_have_text("50")
    expect(page.locator("#analytics-favorite")).to_have_text(
        "Multiplication"
    )

    page.select_option("#analytics-filter", "divide")

    expect(page.locator("#analytics-total")).to_have_text("0")
    expect(page.locator("#analytics-recent")).to_have_text(
        "No saved calculations."
    )

    page.select_option("#analytics-filter", "")

    expect(page.locator("#analytics-total")).to_have_text("2")


def test_analytics_updates_after_edit_and_delete(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)

    expect(page.locator("#analytics-panel")).to_be_visible()
    expect(page.locator("#analytics-status")).to_have_text(
        "Analytics updated."
    )

    save_calculation(page, 20, 10, "add")
    expect(page.locator("#analytics-result")).to_have_text("30")

    row = page.locator("#bread-history tr")
    row.get_by_role("button", name="Edit").click()

    save = page.locator("#bread-save")
    expect(save).to_have_text("Update Calculation")
    expect(page.locator("#bread-a")).to_have_value("20")
    expect(page.locator("#bread-b")).to_have_value("10")

    page.fill("#bread-a", "50")
    expect(page.locator("#bread-a")).to_have_value("50")
    expect(page.locator("#bread-b")).to_have_value("10")

    with page.expect_response(
        lambda response:
            "/calculations/" in response.url
            and response.request.method == "PUT"
    ) as response_info:
        save.click()

    assert response_info.value.status == 200
    expect(save).to_be_enabled()
    expect(page.locator("#bread-message")).to_contain_text(
        "Calculation updated."
    )
    expect(page.locator("#analytics-result")).to_have_text("60")

    page.once("dialog", lambda dialog: dialog.accept())

    with page.expect_response(
        lambda response:
            "/calculations/" in response.url
            and response.request.method == "DELETE"
    ) as response_info:
        row.get_by_role("button", name="Delete").click()

    assert response_info.value.status == 204

    expect(page.locator("#analytics-total")).to_have_text("0")
    expect(page.locator("#analytics-recent")).to_have_text(
        "No saved calculations."
    )



def test_analytics_unauthorized(page, fastapi_server):
    page.context.clear_cookies()
    page.goto(BASE_URL)

    expect(page.locator("#bread-guest")).to_be_visible()
    expect(page.locator("#analytics-panel")).to_be_hidden()

    response = page.request.get(
        f"{BASE_URL}/reports/calculations"
    )
    assert response.status == 401


def test_analytics_empty_dashboard(page, fastapi_server):
    sign_in(page)
    page.goto(BASE_URL)

    expect(page.locator("#analytics-panel")).to_be_visible()
    expect(page.locator("#analytics-status")).to_have_text(
        "Analytics updated."
    )
    expect(page.locator("#analytics-total")).to_have_text("0")
    expect(page.locator("#analytics-result")).to_have_text("—")
    expect(page.locator("#analytics-operand")).to_have_text("—")
    expect(page.locator("#analytics-favorite")).to_have_text("—")
    expect(page.locator("#analytics-recent")).to_have_text(
        "No saved calculations."
    )
