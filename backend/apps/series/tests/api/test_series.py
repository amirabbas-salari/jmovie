from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from apps.series.models import Series
from core.utils import series_detail_cache_key


class SeriesAPITest(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.series = Series.objects.create(
            title="Dark",
            original_title="Dark",
            imdb_id="tt5753856",
            is_active=True,
        )

    def test_list_and_retrieve_v1_and_cache_invalidation(self):
        res = self.client.get("/api/v1/series/")
        self.assertEqual(res.status_code, 200)
        detail = self.client.get(f"/api/v1/series/{self.series.slug}/")
        self.assertEqual(detail.status_code, 200)
        self.assertIsNotNone(cache.get(series_detail_cache_key(self.series.slug, False)))

        self.series.title = "Dark Updated"
        self.series.save()
        self.assertIsNone(cache.get(series_detail_cache_key(self.series.slug, False)))
