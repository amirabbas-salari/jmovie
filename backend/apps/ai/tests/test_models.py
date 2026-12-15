from django.test import TestCase

from apps.ai.models import AIConversation, AIMessage, MovieRequest


class AIModelTest(TestCase):
    def test_conversation_and_request_str(self):
        req = MovieRequest.objects.create(title="Dune", media_type="movie")
        self.assertIn("Dune", str(req))
        conv = AIConversation.objects.create(session_id="s1")
        msg = AIMessage.objects.create(conversation=conv, role="user", content="hello")
        self.assertEqual(str(msg), "user: hello")
