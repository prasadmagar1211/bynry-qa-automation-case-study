import os
import pytest
from playwright.sync_api import expect
from pages.login_page import LoginPage
from utils.config import load_config

CONFIG = load_config()

@pytest.mark.smoke
def test_user_login(page):
    base_url = CONFIG["tenants"]["company1"]["web_url"]
    password = os.environ["COMPANY1_ADMIN_PASSWORD"]

    login = LoginPage(page)
    login.open(base_url)
    login.login("admin@company1.com", password)

    # wait_for_url waits for asynchronous authentication/navigation.
    login.wait_for_dashboard()
    expect(page.locator(".welcome-message")).to_contain_text("Welcome")


@pytest.mark.security
def test_multi_tenant_access(page):
    base_url = CONFIG["tenants"]["company2"]["web_url"]
    password = os.environ["COMPANY2_EMPLOYEE_PASSWORD"]

    login = LoginPage(page)
    login.open(base_url)
    login.login("user@company2.com", password)
    login.wait_for_dashboard()

    # Wait for the dynamic project list before reading it.
    cards = page.locator(".project-card")
    expect(cards.first).to_be_visible(timeout=20000)

    # Avoid locator.all() before loading completes. Check every rendered card.
    for i in range(cards.count()):
        expect(cards.nth(i)).to_contain_text("Company2")
