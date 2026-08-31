import os
import uuid
import pytest
from playwright.sync_api import expect
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from pages.login_page import LoginPage
from pages.projects_page import ProjectsPage
from utils.api_client import ApiClient
from utils.config import load_config

CONFIG = load_config()

@pytest.mark.integration
@pytest.mark.security
def test_project_creation_flow(page):
    tenant1 = CONFIG["tenants"]["company1"]
    tenant2 = CONFIG["tenants"]["company2"]
    project_name = f"QA-Auto-{uuid.uuid4().hex[:8]}"
    payload = {
        "name": project_name,
        "description": "Created by automated integration test",
        "team_members": []
    }

    api = ApiClient(
        CONFIG["api_base_url"],
        os.environ["COMPANY1_API_TOKEN"],
        tenant1["id"]
    )

    project_id = None
    try:
        # 1. API - create unique project and validate contract.
        response = api.create_project(payload)
        assert response.status_code == 201, response.text
        body = response.json()
        project_id = body["id"]
        assert body["name"] == project_name
        assert body["status"] == "active"

        # 2. Web UI - authenticate to the same tenant and verify visibility.
        login = LoginPage(page)
        login.open(tenant1["web_url"])
        login.login("admin@company1.com", os.environ["COMPANY1_ADMIN_PASSWORD"])
        login.wait_for_dashboard()

        projects = ProjectsPage(page)
        projects.open(tenant1["web_url"])
        projects.expect_project_visible(project_name)

        # 3. Security - log into another tenant in a fresh context.
        other_context = page.context.browser.new_context()
        other_page = other_context.new_page()
        try:
            other_login = LoginPage(other_page)
            other_login.open(tenant2["web_url"])
            other_login.login("user@company2.com", os.environ["COMPANY2_EMPLOYEE_PASSWORD"])
            other_login.wait_for_dashboard()
            other_projects = ProjectsPage(other_page)
            other_projects.open(tenant2["web_url"])
            other_projects.expect_project_absent(project_name)
        finally:
            other_context.close()

        # API-level isolation is also important; UI-only checks are insufficient.
        company2_api = ApiClient(
            CONFIG["api_base_url"],
            os.environ["COMPANY2_API_TOKEN"],
            tenant2["id"]
        )
        forbidden = company2_api.get_project(project_id)
        assert forbidden.status_code in (403, 404)

        # 4. Mobile - optional BrowserStack real-device check.
        if os.getenv("RUN_BROWSERSTACK") == "1":
            options = {
                "bstack:options": {
                    "userName": os.environ["BROWSERSTACK_USERNAME"],
                    "accessKey": os.environ["BROWSERSTACK_ACCESS_KEY"],
                    "deviceName": os.getenv("BS_DEVICE", "Samsung Galaxy S23"),
                    "osVersion": os.getenv("BS_OS_VERSION", "13.0"),
                    "projectName": "WorkFlow Pro QA",
                    "sessionName": "Project creation flow"
                },
                "browserName": "Chrome"
            }
            driver = webdriver.Remote(
                command_executor=CONFIG["browserstack"]["hub_url"],
                options=webdriver.ChromeOptions().from_capabilities(options)
            )
            try:
                driver.get(f'{tenant1["web_url"]}/login')
                WebDriverWait(driver, 20).until(
                    EC.visibility_of_element_located((By.ID, "email"))
                ).send_keys("admin@company1.com")
                driver.find_element(By.ID, "password").send_keys(
                    os.environ["COMPANY1_ADMIN_PASSWORD"]
                )
                driver.find_element(By.ID, "login-btn").click()
                driver.get(f'{tenant1["web_url"]}/projects')
                WebDriverWait(driver, 30).until(
                    EC.presence_of_element_located(
                        (By.XPATH, f"//*[contains(@class,'project-card') and contains(.,'{project_name}')]")
                    )
                )
            finally:
                driver.quit()
    finally:
        # Cleanup prevents test pollution and makes reruns independent.
        if project_id is not None:
            cleanup = api.delete_project(project_id)
            assert cleanup.status_code in (200, 204, 404)
