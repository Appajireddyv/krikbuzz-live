from unittest.mock import patch

from rest_framework.test import APITestCase
from .models import ChatMessage, User


class ChatTests(APITestCase):
    url = "/api/matches/demo/chat"

    def setUp(self):
        self.user = User.objects.create_user("c@test.com", "password123", name="C")
        self.client.force_authenticate(self.user)
        # Fake the AI so tests are fast and need no internet
        patcher = patch("core.ai.ask_llm", return_value="ALLOW")
        self.llm = patcher.start()
        self.addCleanup(patcher.stop)

    def send(self, text="Great shot!"):
        return self.client.post(self.url, {"text": text}, format="json").status_code

    def test_sixth_message_is_blocked(self):
        self.assertEqual([self.send() for _ in range(6)], [201] * 5 + [429])

    def test_empty_message(self):
        self.assertEqual(self.send("   "), 400)

    def test_login_required(self):
        self.client.force_authenticate(None)
        self.assertEqual(self.send(), 401)

    def test_ai_blocks_abuse(self):
        self.llm.return_value = "BLOCK"
        self.assertEqual(self.send("something nasty"), 422)
        self.assertEqual(ChatMessage.objects.count(), 0)

    def test_word_list_blocks_without_ai(self):
        self.assertEqual(self.send("you idiot"), 422)
        self.llm.assert_not_called()

    def test_chat_works_when_ai_is_down(self):
        self.llm.side_effect = TimeoutError
        self.assertEqual(self.send(), 201)