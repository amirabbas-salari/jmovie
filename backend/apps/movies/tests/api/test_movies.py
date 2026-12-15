from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from apps.movies.models import Movie
from core.utils import movie_detail_cache_key


class MovieAPITest(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.movie = Movie.objects.create(
            title="Inception",
            original_title="Inception",
            imdb_id="tt1375666",
            runtime=148,
            is_active=True,
        )

    def test_list_and_retrieve_v1_and_cache_invalidation_on_save(self):
        res = self.client.get("/api/v1/movies/")
        self.assertEqual(res.status_code, 200)
        detail = self.client.get(f"/api/v1/movies/{self.movie.slug}/")
        self.assertEqual(detail.status_code, 200)
        self.assertIsNotNone(cache.get(movie_detail_cache_key(self.movie.slug, False)))

        self.movie.title = "Inception Updated"
        self.movie.save()
        self.assertIsNone(cache.get(movie_detail_cache_key(self.movie.slug, False)))
