# WorkFlow Pro - QA Automation Case Study

## Overview

This repository contains my solution for the Bynry Automation Engineering Intern case study.

The project demonstrates a QA automation approach for a multi-tenant B2B SaaS platform using:

- Python
- pytest
- Playwright
- REST API testing
- BrowserStack concepts
- Cross-browser testing
- Multi-tenant validation
- CI/CD-ready test organization

## Project Structure

```text
workflowpro-qa-automation/
│
├── config/
│   └── config.yaml
│
├── data/
│   └── users.json
│
├── pages/
│   ├── login_page.py
│   └── projects_page.py
│
├── tests/
│   ├── api/
│   ├── ui/
│   │   └── test_login_reliable.py
│   └── integration/
│       └── test_project_creation_flow.py
│
├── utils/
│   ├── api_client.py
│   └── config.py
│
├── conftest.py
├── pytest.ini
├── requirements.txt
└── README.md
```

## Part 1 - Flaky Login Test

The original login test can become flaky because it performs assertions immediately after clicking the login button.

The application uses asynchronous navigation and dynamic dashboard loading, so the test may execute assertions before the page is ready.

The improved implementation uses Playwright condition-based waits such as:

```python
page.wait_for_url("**/dashboard", timeout=20000)
expect(page.locator(".welcome-message")).to_be_visible(timeout=15000)
```

Other improvements include:

- Playwright auto-waiting assertions
- Environment variables for credentials
- Page Object Model
- Waiting for dynamically loaded project data
- Isolated browser contexts
- Stable selectors
- CI failure diagnostics

Fixed sleeps such as `time.sleep()` are avoided because they make tests slower without guaranteeing that the application is ready.

## Part 2 - Framework Design

The framework separates test responsibilities into different layers.

### Page Objects

Reusable UI actions are stored inside the `pages` directory.

Examples:

- `LoginPage`
- `ProjectsPage`

This reduces duplicated selectors and login/navigation logic.

### API Layer

`utils/api_client.py` provides reusable API operations such as:

- Create project
- Get project
- Delete project

It also handles authentication and tenant headers.

### Configuration

Environment-specific configuration is stored separately from test logic.

Sensitive information such as:

- Passwords
- API tokens
- BrowserStack credentials

should be supplied using environment variables or CI/CD secrets and should never be committed to GitHub.

### Test Data

Each test should create independent data.

For example, project names use UUID values:

```python
project_name = f"QA-Auto-{uuid.uuid4().hex[:8]}"
```

This prevents collisions during parallel execution.

## Part 3 - API + UI Integration Testing

The integration test validates the complete project creation flow.

### Test Flow

1. Create a project through the REST API.
2. Validate the API response.
3. Login to the correct tenant using Playwright.
4. Verify that the project appears in the web application.
5. Login to another tenant.
6. Verify that the project is not visible there.
7. Attempt cross-tenant API access.
8. Validate the project on a BrowserStack mobile device when enabled.
9. Delete the generated project during cleanup.

## Tenant Isolation

Tenant isolation is validated at both UI and API levels.

The project created for Company1 should be visible to Company1 but must not be accessible to Company2.

For direct cross-tenant API access, the expected response is assumed to be:

```text
403 Forbidden
or
404 Not Found
```

The exact expected behavior should be confirmed with the product/API specification.

## Cross-Browser Testing

Playwright allows the same tests to run against:

- Chromium
- Firefox
- WebKit

Example:

```bash
pytest tests/ui --browser chromium
pytest tests/ui --browser firefox
pytest tests/ui --browser webkit
```

## BrowserStack Strategy

BrowserStack can be used for real-device and browser coverage.

For normal pull requests, I would run critical tests on Chromium.

A wider browser/device matrix can run nightly or before releases to reduce execution time and BrowserStack usage cost.

For a native Android/iOS application, Appium would be used with BrowserStack rather than treating it as a normal desktop web test.

## Installation

Clone the repository:

```bash
git clone https://github.com/prasadmagar1211/bynry-qa-automation-case-study.git
cd bynry-qa-automation-case-study
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Install Playwright browsers:

```bash
playwright install
```

## Running Tests

Run all tests:

```bash
pytest
```

Run UI tests:

```bash
pytest tests/ui -v
```

Run integration tests:

```bash
pytest tests/integration -v
```

Run tests in parallel:

```bash
pytest -n auto
```

## Required Environment Variables

The sample framework expects:

```text
COMPANY1_ADMIN_PASSWORD
COMPANY2_EMPLOYEE_PASSWORD
COMPANY1_API_TOKEN
COMPANY2_API_TOKEN
```

For BrowserStack:

```text
BROWSERSTACK_USERNAME
BROWSERSTACK_ACCESS_KEY
```

Credentials should not be committed to the repository.

## Reporting

The framework can generate pytest HTML reports:

```bash
pytest --html=reports/report.html --self-contained-html
```

For CI failures, I would also retain:

- Screenshots
- Playwright traces
- Browser/device information
- Relevant API error information
- Generated test-data identifiers

Sensitive values should be removed from logs.

## Assumptions

Because WorkFlow Pro is a hypothetical application used for this assessment, I made the following assumptions:

- The provided URLs and credentials represent a QA environment.
- Successful project creation returns HTTP `201`.
- Project GET and DELETE endpoints are available.
- Test accounts have an approved way to handle or bypass 2FA in QA.
- Cross-tenant project access returns `403` or `404`.
- BrowserStack credentials are provided through environment variables.
- Test data can be safely created and removed in the QA environment.

These assumptions would be confirmed with the QA/development team before implementing the tests against a real system.

## Testing Approach

My main goal is to keep the automation reliable and maintainable.

I prefer:

- Condition-based waits instead of fixed delays
- Independent test data
- API-based setup and cleanup
- Reusable Page Objects
- Cross-tenant security validation
- Cross-browser coverage
- Useful failure diagnostics
- Secrets outside source control

The framework is designed so that fast API and smoke tests can run on pull requests, while larger cross-browser and BrowserStack suites can run nightly or before releases.
