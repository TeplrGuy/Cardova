"""Run health or authenticated project load tests against an explicit host."""

import os
from urllib.parse import urlsplit

from locust import HttpUser, between, events, task
from locust.exception import StopUser

from performance.thresholds import passes_thresholds


class HealthUser(HttpUser):
    wait_time = between(0.5, 1)

    @task
    def health(self):
        self.client.get("/health", name="GET /health")


class ProjectUser(HttpUser):
    wait_time = between(0.5, 1)

    def on_start(self):
        self.token = os.environ.get("LOCUST_ACCESS_TOKEN")
        self.client_name = os.environ.get("LOCUST_PROJECT_CLIENT")
        self.project_id = os.environ.get("LOCUST_PROJECT_ID")
        target = urlsplit(self.host or "")
        secure_target = target.scheme == "https" or (
            target.scheme == "http" and target.hostname in {"localhost", "127.0.0.1", "::1"}
        )
        if (
            not self.token
            or not self.client_name
            or not self.project_id
            or not self.project_id.isascii()
            or not self.project_id.isdecimal()
            or int(self.project_id) < 1
            or not secure_target
        ):
            self.environment.process_exit_code = 2
            print(
                "ProjectUser requires LOCUST_ACCESS_TOKEN, LOCUST_PROJECT_CLIENT, "
                "a positive LOCUST_PROJECT_ID, and an HTTPS or loopback host."
            )
            raise StopUser()

    @task
    def projects(self):
        headers = {"Authorization": f"Bearer {self.token}"}
        self.client.get(
            "/projects", params={"client": self.client_name}, headers=headers, name="GET /projects"
        )
        self.client.get(
            f"/projects/{self.project_id}", headers=headers, name="GET /projects/:id"
        )


@events.quitting.add_listener
def enforce_thresholds(environment, **_kwargs):
    total = environment.stats.total
    p95 = total.get_response_time_percentile(0.95) if total.num_requests else None
    if not passes_thresholds(total.num_requests, total.num_failures, p95):
        environment.process_exit_code = environment.process_exit_code or 1
        print("Performance thresholds failed: require requests, p95 under 500 ms and errors under 1%.")
