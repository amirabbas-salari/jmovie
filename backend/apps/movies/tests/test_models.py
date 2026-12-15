import datetime

from django.test import TestCase

from apps.movies.models import Movie


class MovieModelTest(TestCase):
    def test_slug_and_year_populated_on_save(self):
        movie = Movie.objects.create(
            title="میان ستاره‌ای",
            original_title="Interstellar",
            imdb_id="tt0816692",
            release_date=datetime.date(2014, 11, 7),
            runtime=169,
        )
        self.assertEqual(movie.slug, "interstellar-tt0816692")
        self.assertEqual(movie.year, 2014)
