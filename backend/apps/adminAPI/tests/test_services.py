from django.test import TestCase

from apps.adminAPI.services import importexport
from apps.movies.models import Movie


class AdminServiceTest(TestCase):
    def test_import_export_movie_roundtrip(self):
        movie, created = importexport.import_movie_item(
            {"imdb_id": "tt0000801", "title": "Export Test", "runtime": 100}
        )
        self.assertTrue(created)
        exported = importexport.export_movie(Movie.objects.get(pk=movie.pk))
        self.assertEqual(exported["imdb_id"], "tt0000801")
