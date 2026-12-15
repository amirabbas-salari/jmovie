from django.test import TestCase

from apps.movies.models import Movie
from apps.people.models import Person
from apps.search.selectors import global_search, search_movies, search_series
from apps.series.models import Series


class SearchSelectorTest(TestCase):
    def test_global_search_excludes_inactive_media(self):
        Movie.objects.create(title="Active Film", imdb_id="tt0000601", runtime=90, is_active=True)
        Movie.objects.create(title="Hidden Film", imdb_id="tt0000602", runtime=90, is_active=False)
        Series.objects.create(title="Active Show", imdb_id="tt0000603", is_active=True)
        Series.objects.create(title="Hidden Show", imdb_id="tt0000604", is_active=False)
        Person.objects.create(name="Active Star", tmdb_id=601)

        self.assertEqual(len(list(search_movies("Film"))), 1)
        self.assertEqual(len(list(search_series("Show"))), 1)
        res = global_search("Active")
        self.assertEqual(len(list(res["movies"])), 1)
        self.assertEqual(len(list(res["series"])), 1)
        self.assertEqual(len(list(res["people"])), 1)
