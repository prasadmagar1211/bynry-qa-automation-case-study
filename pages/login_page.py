from playwright.sync_api import expect

class LoginPage:
    def __init__(self, page):
        self.page = page
        self.email = page.locator("#email")
        self.password = page.locator("#password")
        self.login_button = page.locator("#login-btn")

    def open(self, base_url):
        self.page.goto(f"{base_url}/login", wait_until="domcontentloaded")

    def login(self, email, password):
        self.email.fill(email)
        self.password.fill(password)
        self.login_button.click()

    def wait_for_dashboard(self):
        self.page.wait_for_url("**/dashboard", timeout=20000)
        expect(self.page.locator(".welcome-message")).to_be_visible(timeout=15000)
