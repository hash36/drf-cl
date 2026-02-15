from rest_framework.test import APITestCase


class OpenApiSchemaTests(APITestCase):
    def test_openapi_is_public(self):
        response = self.client.get("/openapi.json")
        self.assertEqual(response.status_code, 200)

    def test_openapi_contains_project_endpoints_but_not_self(self):
        response = self.client.get("/openapi.json")
        self.assertEqual(response.status_code, 200)

        payload = response.json()
        paths = payload.get("paths", {})

        self.assertIn("/health/", paths)
        self.assertIn("/api/v1/polls/questions/", paths)
        self.assertNotIn("/openapi.json", paths)
