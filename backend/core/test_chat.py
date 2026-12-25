from rest_framework.test import APITestCase
from .models import User


class ChatTests(APITestCase):
    url = "/api/matches/demo/chat"

    def setUp(self):
        self.user = User.objects.create_user("c@test.com", "password123", name="C")
        self.client.force_authenticate(self.user)

    def send(self, text="Great shot!"):
        return self.client.post(self.url, {"text": text}, format="json").status_code

    def test_sixth_message_is_blocked(self):
        self.assertEqual([self.send() for _ in range(6)], [201] * 5 + [429])

    def test_empty_message(self):
        self.assertEqual(self.send("   "), 400)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.send(), 401)