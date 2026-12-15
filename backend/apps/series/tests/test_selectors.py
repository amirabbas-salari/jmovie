from django.test import TestCase

from apps.downloads.models import Download
from apps.series.models import Episode, Season, Series
from apps.series.selectors import get_public_series_queryset, get_series_without_downloads_queryset


class SeriesSelectorTest(TestCase):
    def test_without_downloads_considers_episodes(self):
        s_with = Series.objects.create(title="With Ep DL", imdb_id="tt0000202")
        s_without = Series.objects.create(title="Without DL", imdb_id="tt0000203")
        season = Season.objects.create(series=s_with, season_number=1)
        ep = Episode.objects.create(season=season, episode_number=1, title="Ep1")
        Download.objects.create(content_object=ep, quality="720p", url="https://cdn.example.com/s01e01.mkv")
        self.assertEqual(get_public_series_queryset().count(), 2)
        self.assertEqual(list(get_series_without_downloads_queryset().values_list("id", flat=True)), [s_without.id])
