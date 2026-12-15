from django.test import TestCase

from apps.genres.models import Genre
from apps.movies.services import create_movie, toggle_movie_active


class MovieServiceTest(TestCase):
    def test_create_and_toggle_movie(self):
        action = Genre.objects.create(name="Action", slug="action")
        movie = create_movie(
            validated_data={"title": "Test", "imdb_id": "tt0000101", "runtime": 120},
            genres=[action],
        )
        self.assertEqual(movie.genres.count(), 1)
        toggle_movie_active(movie)
        movie.refresh_from_db()
        self.assertFalse(movie.is_active)
