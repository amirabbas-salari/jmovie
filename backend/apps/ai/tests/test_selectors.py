from django.test import TestCase

from apps.ai.models import MovieRequest
from apps.ai.selectors import get_movie_requests_queryset


class AISelectorTest(TestCase):
    def test_filter_movie_requests(self):
        MovieRequest.objects.create(title="A", media_type="movie", status="pending")
        MovieRequest.objects.create(title="B", media_type="series", status="approved")
        self.assertEqual(get_movie_requests_queryset(status="pending").count(), 1)
        self.assertEqual(get_movie_requests_queryset(media_type="series").count(), 1)
