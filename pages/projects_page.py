from playwright.sync_api import expect

class ProjectsPage:
    def __init__(self, page):
        self.page = page

    def open(self, base_url):
        self.page.goto(f"{base_url}/projects", wait_until="domcontentloaded")

    def project_card(self, project_name):
        return self.page.locator(".project-card", has_text=project_name)

    def expect_project_visible(self, project_name):
        expect(self.project_card(project_name)).to_be_visible(timeout=20000)

    def expect_project_absent(self, project_name):
        expect(self.project_card(project_name)).to_have_count(0, timeout=10000)
