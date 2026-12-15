from django.test import TestCase
from rest_framework.test import APIClient

from apps.movies.models import Movie
from apps.series.models import Series


class SearchApiTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        Movie.objects.create(title="Inception", imdb_id="tt1375666", runtime=148, is_active=True)
        Series.objects.create(title="Dark", imdb_id="tt5753856", is_active=True)

    def test_global_search_empty_returns_empty_lists(self):
        res = self.client.get("/api/v1/search/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data, {"movies": [], "series": [], "people": []})

    def test_movie_and_series_search(self):
        m = self.client.get("/api/v1/search/movies/?q=Inception")
        self.assertEqual(m.status_code, 200)
        self.assertEqual(len(m.data), 1)
        s = self.client.get("/api/v1/search/series/?q=Dark")
        self.assertEqual(s.status_code, 200)
        self.assertEqual(len(s.data), 1)
