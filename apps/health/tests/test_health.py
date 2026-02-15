from django.test import SimpleTestCase


class HealthEndpointTests(SimpleTestCase):
    def test_health_ok(self):
        response = self.client.get("/health/")
        self.assertEqual(response.status_code, 200)

        payload = response.json()
        self.assertEqual(payload, {"status": "ok"})

    def test_health_method_not_allowed(self):
        response = self.client.post("/health/", data={}, content_type="application/json")
        self.assertEqual(response.status_code, 405)
