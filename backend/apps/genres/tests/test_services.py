from django.test import TestCase

from apps.genres.services import resolve_or_create_genre


class GenreServiceTest(TestCase):
    def test_resolve_or_create_genre_idempotent(self):
        g1 = resolve_or_create_genre({"tmdb_id": 28, "name": "اکشن"})
        g2 = resolve_or_create_genre({"tmdb_id": 28, "name": "اکشن"})
        self.assertEqual(g1.id, g2.id)
