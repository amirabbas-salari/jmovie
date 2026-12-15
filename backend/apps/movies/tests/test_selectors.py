from django.test import TestCase

from apps.movies.models import Movie
from apps.movies.selectors import get_movies_without_downloads_queryset, get_public_movies_queryset


class MovieSelectorTest(TestCase):
    def test_public_queryset_excludes_inactive_drafts(self):
        Movie.objects.create(title="Active", imdb_id="tt0000102", runtime=100, is_active=True)
        Movie.objects.create(title="Draft", imdb_id="tt0000103", runtime=100, is_active=False)
        self.assertEqual(get_public_movies_queryset().count(), 1)
        self.assertEqual(get_movies_without_downloads_queryset().count(), 2)
