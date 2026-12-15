from django.test import TestCase

from apps.series.services import create_series, toggle_series_active


class SeriesServiceTest(TestCase):
    def test_create_and_toggle_series(self):
        series = create_series(validated_data={"title": "Test Series", "imdb_id": "tt0000201"})
        self.assertTrue(series.is_active)
        toggle_series_active(series)
        series.refresh_from_db()
        self.assertFalse(series.is_active)
