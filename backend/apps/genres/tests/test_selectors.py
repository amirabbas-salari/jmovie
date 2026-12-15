from django.test import TestCase

from apps.genres.models import Genre
from apps.genres.selectors import get_admin_genres_queryset, get_public_genres_queryset


class GenreSelectorTest(TestCase):
    def test_admin_queryset_annotates_counts(self):
        Genre.objects.create(name="Drama", slug="drama")
        row = get_admin_genres_queryset().first()
        self.assertEqual(row.movies_count, 0)
        self.assertEqual(row.series_count, 0)
        self.assertEqual(get_public_genres_queryset().count(), 1)
