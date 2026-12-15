from django.contrib.contenttypes.models import ContentType
from django.test import TestCase

from apps.downloads.models import Download
from apps.downloads.selectors import get_orphan_downloads_queryset
from apps.movies.models import Movie


class DownloadSelectorTest(TestCase):
    def test_orphan_downloads_queryset(self):
        ct = ContentType.objects.get_for_model(Movie)
        Download.objects.create(
            content_type=ct,
            object_id=999999,
            quality="720p",
            url="https://cdn.example.com/o.mkv",
        )
        self.assertEqual(get_orphan_downloads_queryset().count(), 1)
