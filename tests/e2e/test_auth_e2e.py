"""Module 13: JWT authentication end-to-end tests."""

from uuid import uuid4

import pytest
from playwright.sync_api import expect

BASE_URL = "http://localhost:8000"

pytestmark = pytest.mark.e2e


@pytest.fixture
def test_user():
    unique_id = uuid4().hex[:12]
    return {
        "username": f"user_{unique_id}",
        "email": f"{unique_id}@example.com",
        "password": "SecurePass123!",
    }


def fill_registration(page, user):
    page.goto(f"{BASE_URL}/register")
    page.fill("#username", user["username"])
    page.fill("#email", user["email"])
    page.fill("#password", user["password"])
    page.fill("#confirm-password", user["password"])


def create_account(page, user):
    response = page.request.post(
        f"{BASE_URL}/register",
        data=user,
    )
    assert response.status == 201


def fill_login(page, user, password):
    page.goto(f"{BASE_URL}/login")
    page.fill("#email", user["email"])
    page.fill("#password", password)


def test_register_success(page, fastapi_server, test_user):
    fill_registration(page, test_user)

    page.get_by_role("button", name="Create Account").click()

    expect(page.locator("#message")).to_contain_text(
        "Registration successful!"
    )


def test_login_success(page, fastapi_server, test_user):
    create_account(page, test_user)
    fill_login(page, test_user, test_user["password"])

    page.get_by_role("button", name="Log In").click()

    expect(page.locator("#message")).to_contain_text(
        "Login successful!"
    )


def test_register_short_password(page, fastapi_server, test_user):
    test_user["password"] = "short"
    fill_registration(page, test_user)

    page.get_by_role("button", name="Create Account").click()

    expect(page.locator("#message")).to_have_text(
        "Password must be at least 8 characters."
    )


def test_login_wrong_password(page, fastapi_server, test_user):
    create_account(page, test_user)
    fill_login(page, test_user, "WrongPassword!")

    with page.expect_response(
        lambda response: response.url == f"{BASE_URL}/login"
        and response.request.method == "POST"
    ) as response_info:
        page.get_by_role("button", name="Log In").click()

    assert response_info.value.status == 401

    expect(page.locator("#message")).to_have_text(
        "Invalid email or password."
    )


def test_register_duplicate(page, fastapi_server, test_user):
    create_account(page, test_user)
    fill_registration(page, test_user)

    page.get_by_role("button", name="Create Account").click()

    expect(page.locator("#message")).to_contain_text(
        "Username or email already exists."
    )


def test_jwt_authentication(page, fastapi_server, test_user):
    create_account(page, test_user)
    fill_login(page, test_user, test_user["password"])

    page.get_by_role("button", name="Log In").click()

    expect(page.locator("#message")).to_contain_text(
        "Login successful!"
    )

    cookies = page.context.cookies()

    token_cookie = next(
        cookie for cookie in cookies
        if cookie["name"] == "access_token"
    )

    assert token_cookie["httpOnly"] is True

    response = page.request.get(f"{BASE_URL}/me")

    assert response.status == 200
    assert response.json()["email"] == test_user["email"]


def test_unauthorized_access(page, fastapi_server):
    page.context.clear_cookies()

    response = page.request.get(f"{BASE_URL}/me")

    assert response.status == 401
