from django.test import TestCase
from rest_framework.test import APIClient

from apps.genres.models import Genre
from apps.movies.models import Movie


class GenreAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.genre = Genre.objects.create(name="Action", slug="action", is_active=True)
        self.hidden_genre = Genre.objects.create(name="Hidden", slug="hidden", is_active=False)
        m_active = Movie.objects.create(title="A", imdb_id="tt0009101", runtime=90, is_active=True)
        m_hidden = Movie.objects.create(title="H", imdb_id="tt0009102", runtime=90, is_active=False)
        self.genre.movies.add(m_active, m_hidden)

    def test_list_and_retrieve_excludes_inactive_genres_and_media(self):
        res = self.client.get("/api/v1/genres/")
        self.assertEqual(res.status_code, 200)
        slugs = [g["slug"] for g in res.data["results"]]
        self.assertIn("action", slugs)
        self.assertNotIn("hidden", slugs)

        detail = self.client.get("/api/v1/genres/action/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(len(detail.data["movies"]), 1)
        self.assertEqual(detail.data["movies"][0]["title"], "A")
