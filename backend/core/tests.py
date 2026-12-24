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


class RoleTests(APITestCase):
    url = "/api/matches/demo/simulate"

    def signup(self):
        body = {"email": "f@test.com", "password": "password123", "name": "F", "role": "admin"}
        return self.client.post("/api/auth/signup", body, format="json").data

    def test_signup_cannot_choose_admin(self):
        self.assertEqual(self.signup()["user"]["role"], "fan")

    def test_anonymous_gets_401(self):
        self.assertEqual(self.client.post(self.url).status_code, 401)

    def test_fan_gets_403(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.signup()['token']}")
        self.assertEqual(self.client.post(self.url).status_code, 403)