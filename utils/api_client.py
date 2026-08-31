import time
import requests

class ApiClient:
    def __init__(self, base_url, token, tenant_id, timeout=15):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {token}",
            "X-Tenant-ID": tenant_id,
            "Content-Type": "application/json",
        })
        self.timeout = timeout

    def request(self, method, path, retries=2, **kwargs):
        last_error = None
        for attempt in range(retries + 1):
            try:
                response = self.session.request(
                    method, f"{self.base_url}{path}",
                    timeout=self.timeout, **kwargs
                )
                return response
            except requests.RequestException as exc:
                last_error = exc
                if attempt < retries:
                    time.sleep(1 + attempt)
        raise last_error

    def create_project(self, payload):
        return self.request("POST", "/api/v1/projects", json=payload)

    def get_project(self, project_id):
        return self.request("GET", f"/api/v1/projects/{project_id}")

    def delete_project(self, project_id):
        return self.request("DELETE", f"/api/v1/projects/{project_id}")
