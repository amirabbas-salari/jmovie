from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient


class AIApiTest(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_empty_message_rejected(self):
        res = self.client.post("/api/v1/ai/chat/", {"message": "   "}, format="json")
        self.assertEqual(res.status_code, 400)

    @override_settings(OPENROUTER_API_KEY="test-key", OPENROUTER_MODEL="test-model")
    @patch("apps.ai.api.v1.views.public.JMovieAgent.run", return_value="پاسخ تست")
    def test_chat_creates_guest_conversation(self, mock_run):
        res = self.client.post("/api/v1/ai/chat/", {"message": "سلام"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["message"], "پاسخ تست")
        self.assertIsNotNone(res.data["session_id"])
