from django.test import TestCase

from apps.ai.tools import create_movie_request, search_local_movies
from apps.movies.models import Movie
from apps.series.models import Series


class AIToolsTest(TestCase):
    def test_search_local_movies_filters_inactive_series_and_dedups_requests(self):
        Movie.objects.create(title="Test Film", imdb_id="tt0000701", runtime=90, is_active=True)
        Series.objects.create(title="Test Series", imdb_id="tt0000702", is_active=False)
        res = search_local_movies("Test")
        self.assertEqual(len(res["movies"]), 1)
        self.assertEqual(len(res["series"]), 0)

        r1 = create_movie_request(title="Interstellar", media_type="movie")
        r2 = create_movie_request(title="interstellar", media_type="movie")
        self.assertTrue(r1["created"])
        self.assertFalse(r2["created"])
