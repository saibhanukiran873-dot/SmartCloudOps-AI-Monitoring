"""
Locust performance test file for SmartCloudOps AI
"""

import json
import random

from locust import HttpUser, between, task


class SmartCloudOpsUser(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        """Setup user session with existing enterprise user"""
        # Use existing enterprise users for reliable testing
        enterprise_users = [
            {"username": "admin", "email": "admin@enterprise.com", "password": "admin123"},
            {"username": "operator", "email": "operator@enterprise.com", "password": "operator123"},
            {"username": "viewer", "email": "viewer@enterprise.com", "password": "viewer123"},
            {"username": "analyst", "email": "analyst@enterprise.com", "password": "analyst123"},
        ]

        # Select a random enterprise user
        user = random.choice(enterprise_users)

        # Login with enterprise user
        login_data = {
            "email": user["email"],
            "password": user["password"],
        }
        response = self.client.post(
            "/auth/login", json=login_data, catch_response=True
        )
        if response.status_code == 200:
            self.token = response.json().get("token")
        else:
            self.token = None
            response.failure(f"Login failed: {response.text}")

    @property
    def headers(self):
        if hasattr(self, "token") and self.token:
            return {"Authorization": f"Bearer {self.token}"}
        return {}

    @task(10)
    def health_check(self):
        """Test health endpoint"""
        self.client.get("/health")

    @task(8)
    def get_dashboard(self):
        """Test dashboard data"""
        self.client.get("/api/dashboard/summary", headers=self.headers)

    @task(6)
    def list_anomalies(self):
        """Test anomaly listing"""
        self.client.get("/api/anomalies/", headers=self.headers)

    @task(4)
    def get_metrics(self):
        """Test metrics endpoint"""
        self.client.get("/api/monitoring/metrics", headers=self.headers)

    @task(3)
    def ml_model_info(self):
        """Test ML model info"""
        self.client.get("/api/ml/model/info", headers=self.headers)

    @task(2)
    def create_anomaly(self):
        """Test anomaly creation"""
        anomaly_data = {
            "metric_name": f"cpu_usage_{random.randint(1, 100)}",
            "value": random.uniform(0, 100),
            "threshold": 80.0,
            "severity": random.choice(["low", "medium", "high"]),
            "source": "test_load",
        }
        self.client.post("/api/anomalies/", json=anomaly_data, headers=self.headers)

    @task(1)
    def run_health_check(self):
        """Test system health check"""
        self.client.post("/api/monitoring/health-check", headers=self.headers)
