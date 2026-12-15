from django.test import TestCase

from apps.content_agent.models import AgentImportedItem, AgentRun
from apps.content_agent.selectors import get_draft_status_counts, get_drafts_queryset


class ContentAgentSelectorTest(TestCase):
    def test_draft_counts_and_filter(self):
        run = AgentRun.objects.create()
        AgentImportedItem.objects.create(
            run=run, media_type="movie", tmdb_id=901, title="A", status="pending"
        )
        AgentImportedItem.objects.create(
            run=run, media_type="series", tmdb_id=902, title="B", status="approved"
        )
        counts = get_draft_status_counts()
        self.assertEqual(counts["pending"], 1)
        self.assertEqual(counts["approved"], 1)
        self.assertEqual(get_drafts_queryset(status_param="pending").count(), 1)
