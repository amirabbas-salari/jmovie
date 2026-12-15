from django.contrib.contenttypes.models import ContentType
from django.test import TestCase

from apps.downloads.models import Download
from apps.downloads.services import delete_downloads_by_url, purge_orphan_downloads
from apps.movies.models import Movie


class DownloadServiceTest(TestCase):
    def test_delete_by_url_and_purge_orphans(self):
        m1 = Movie.objects.create(title="M1", imdb_id="tt0000032", runtime=90)
        Download.objects.create(
            content_object=m1, quality="720p", url="https://cdn.example.com/bad.mkv"
        )
        ct = ContentType.objects.get_for_model(Movie)
        Download.objects.create(
            content_type=ct,
            object_id=999998,
            quality="1080p",
            url="https://cdn.example.com/orphan.mkv",
        )
        deleted = delete_downloads_by_url("https://cdn.example.com/bad.mkv")
        self.assertEqual(len(deleted), 1)
        purged = purge_orphan_downloads()
        self.assertEqual(len(purged), 1)
        self.assertEqual(Download.objects.count(), 0)
