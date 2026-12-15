from django.test import TestCase

from apps.content_agent.models import AgentRun, AgentSettings


class ContentAgentModelTest(TestCase):
    def test_settings_singleton_and_run_created_total(self):
        s = AgentSettings.load()
        self.assertEqual(s.pk, 1)
        run = AgentRun.objects.create(created_movies=2, created_series=3)
        self.assertEqual(run.created_total, 5)
