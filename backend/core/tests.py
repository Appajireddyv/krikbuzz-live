from rest_framework.test import APITestCase


class AuthTests(APITestCase):
    def test_signup_then_login(self):
        body = {"email": "a@test.com", "password": "password123", "name": "A"}
        self.assertEqual(self.client.post("/api/auth/signup", body, format="json").status_code, 201)
        res = self.client.post("/api/auth/login", body, format="json")
        self.assertIn("token", res.data)

    def test_wrong_password(self):
        body = {"email": "x@test.com", "password": "nope"}
        self.assertEqual(self.client.post("/api/auth/login", body, format="json").status_code, 401)