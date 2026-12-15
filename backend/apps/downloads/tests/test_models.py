from django.test import TestCase

from apps.downloads.models import Download
from apps.movies.models import Movie


class DownloadModelTest(TestCase):
    def test_str_representation(self):
        movie = Movie.objects.create(title="Test Movie", imdb_id="tt0000031", runtime=100)
        dl = Download.objects.create(
            content_object=movie,
            quality="1080p",
            language="farsi",
            url="https://cdn.example.com/test.mkv",
        )
        self.assertEqual(str(dl), "1080p - farsi")
