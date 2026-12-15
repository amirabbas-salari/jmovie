import datetime

from django.test import TestCase

from apps.series.models import Episode, Season, Series


class SeriesModelTest(TestCase):
    def test_slug_and_episode_str(self):
        series = Series.objects.create(
            title="برکینگ بد",
            original_title="Breaking Bad",
            imdb_id="tt0903747",
            start_date=datetime.date(2008, 1, 20),
        )
        season = Season.objects.create(series=series, season_number=1)
        ep = Episode.objects.create(season=season, episode_number=1, title="Pilot")
        self.assertEqual(series.slug, "breaking-bad-tt0903747")
        self.assertEqual(series.year, 2008)
        self.assertEqual(str(ep), "S1E1 - Pilot")
