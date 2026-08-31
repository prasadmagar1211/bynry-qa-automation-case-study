# WorkFlow Pro - QA Automation Case Study

## Scope
Sample automation framework for a multi-tenant B2B SaaS product covering:
- Playwright web UI automation
- pytest orchestration
- REST API validation
- tenant isolation/security checks
- BrowserStack real-device concept
- CI-friendly configuration and reports

## Setup
1. Install Python 3.11+.
2. Create a virtual environment.
3. Run `pip install -r requirements.txt`.
4. Run `playwright install`.
5. Set secrets as environment variables. Do not commit credentials.
6. Execute `pytest`.

Example:
`pytest tests/ui --browser chromium --html=reports/report.html --self-contained-html`

Cross-browser:
`pytest tests/ui --browser chromium --browser firefox --browser webkit`

Parallel:
`pytest -n auto`

BrowserStack:
Set `RUN_BROWSERSTACK=1`, `BROWSERSTACK_USERNAME`, and `BROWSERSTACK_ACCESS_KEY`.
The sample uses a mobile web session. For a native iOS/Android app, use Appium capabilities and app identifiers instead.

## Case Study Document

Detailed case study response:
View Case Study Document - https://docs.google.com/document/d/1Xs3llG2sK5AmPRrhc6Jb_jdhY40rKv8evBdM9WbDw68/edit?tab=t.0#heading=h.9835jupp2gm

## Required environment variables
- COMPANY1_ADMIN_PASSWORD
- COMPANY2_EMPLOYEE_PASSWORD
- COMPANY1_API_TOKEN
- COMPANY2_API_TOKEN
- BROWSERSTACK_USERNAME (mobile run only)
- BROWSERSTACK_ACCESS_KEY (mobile run only)

## Notes
The WorkFlow Pro application and credentials in the assessment are assumed examples, so the repository demonstrates the intended implementation pattern. Selectors, authentication details, API host, 2FA bypass strategy, and BrowserStack capabilities should be aligned with the real test environment before execution.
