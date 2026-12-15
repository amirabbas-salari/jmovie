from io import StringIO

from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.core.management import call_command
from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from rest_framework.test import APIClient

from apps.collection.models import Collection, CollectionItem
from apps.comments.models import Comment
from apps.content_agent.models import AgentImportedItem, AgentRun
from apps.downloads.models import Download
from apps.genres.models import Genre
from apps.movies.models import Movie
from apps.series.models import Episode, Season, Series

User = get_user_model()


class ApiV1ContractsIntegrationTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.genre = Genre.objects.create(name="درام", slug="drama")
        self.movie = Movie.objects.create(
            title="فیلم یکپارچگی", imdb_id="tt0009001", runtime=110, is_active=True
        )
        self.movie.genres.add(self.genre)
        self.series = Series.objects.create(
            title="سریال یکپارچگی", imdb_id="tt0009002", is_active=True
        )
        self.series.genres.add(self.genre)

    def test_v1_health_and_catalog_routes_and_no_legacy_duplicates(self):
        for url in (
            "/health/",
            "/api/v1/health/",
            "/api/v1/movies/",
            "/api/v1/series/",
            "/api/v1/genres/",
            "/api/v1/people/",
            "/api/v1/collections/",
            "/api/v1/search/?q=یکپارچگی",
        ):
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"Failed for {url}: {res.status_code}")

        for legacy_url in ("/movies/", "/series/", "/genres/", "/search/?q=یکپارچگی"):
            res = self.client.get(legacy_url)
            self.assertEqual(res.status_code, 404, f"Legacy route still active: {legacy_url}")

    def test_request_id_header_returned_on_responses(self):
        res = self.client.get("/api/v1/health/", HTTP_X_REQUEST_ID="req-integ-123")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.headers.get("X-Request-ID"), "req-integ-123")

    def test_openapi_schema_validates_with_zero_warnings_and_errors(self):
        out = StringIO()
        err = StringIO()
        call_command(
            "spectacular",
            validate=True,
            fail_on_warn=True,
            file="/dev/null",
            stdout=out,
            stderr=err,
        )
        self.assertEqual(err.getvalue().strip(), "")


class AdminQueryCountRegressionTest(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin_perf", email="admin_perf@test.local", password="StrongPass!123"
        )
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

        self.collection = Collection.objects.create(title="کالکشن تست", slug="col-perf")
        self.run = AgentRun.objects.create(status=AgentRun.STATUS_SUCCESS)
        self.movie_ct = ContentType.objects.get_for_model(Movie)
        self.series_ct = ContentType.objects.get_for_model(Series)
        self.episode_ct = ContentType.objects.get_for_model(Episode)

    def _seed_batch(self, start_idx: int, count: int):
        for i in range(start_idx, start_idx + count):
            m = Movie.objects.create(
                title=f"فیلم {i}", imdb_id=f"tt9100{i:03d}", runtime=100, is_active=False
            )
            s = Series.objects.create(
                title=f"سریال {i}", imdb_id=f"tt9200{i:03d}", is_active=False
            )
            season = Season.objects.create(series=s, season_number=1)
            ep = Episode.objects.create(season=season, episode_number=1, title=f"قسمت {i}")

            Comment.objects.create(user=self.admin, text=f"نظر {i}", content_type=self.movie_ct, object_id=m.id)
            Comment.objects.create(user=self.admin, text=f"نظر قسمت {i}", content_type=self.episode_ct, object_id=ep.id)

            Download.objects.create(content_type=self.movie_ct, object_id=m.id, url=f"https://dl.test/m{i}.mkv")
            Download.objects.create(content_type=self.episode_ct, object_id=ep.id, url=f"https://dl.test/e{i}.mkv")

            CollectionItem.objects.create(collection=self.collection, content_type=self.movie_ct, object_id=m.id, order=i)
            CollectionItem.objects.create(collection=self.collection, content_type=self.series_ct, object_id=s.id, order=i + 100)

            AgentImportedItem.objects.create(
                run=self.run,
                media_type="movie",
                tmdb_id=50000 + i,
                imdb_id=m.imdb_id,
                object_id=m.id,
                title=m.title,
            )
            AgentImportedItem.objects.create(
                run=self.run,
                media_type="series",
                tmdb_id=60000 + i,
                imdb_id=s.imdb_id,
                object_id=s.id,
                title=s.title,
            )

    def _count_queries(self, url: str) -> int:
        with CaptureQueriesContext(connection) as ctx:
            res = self.client.get(url)
            self.assertEqual(res.status_code, 200, f"{url} -> {res.status_code}")
        return len(ctx)

    def test_admin_endpoints_are_constant_query_count(self):
        self._seed_batch(1, 2)
        small_counts = {
            url: self._count_queries(url)
            for url in (
                "/api/v1/admin/comments/",
                "/api/v1/admin/downloads/",
                "/api/v1/admin/collection-items/",
                "/api/v1/admin/agent/drafts/?status=all",
            )
        }

        self._seed_batch(10, 6)
        large_counts = {
            url: self._count_queries(url)
            for url in small_counts
        }

        for url in small_counts:
            self.assertEqual(
                large_counts[url],
                small_counts[url],
                f"N+1 detected on {url}: 2-batch={small_counts[url]}, 8-batch={large_counts[url]}",
            )


class PublicPerformanceRegressionTest(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.client = APIClient()
        self.genre = Genre.objects.create(name="اکشن", slug="action-perf")
        self.movie = Movie.objects.create(
            title="فیلم کش", imdb_id="tt0009901", runtime=100, is_active=True
        )
        self.movie.genres.add(self.genre)
        Download.objects.create(
            content_type=ContentType.objects.get_for_model(Movie),
            object_id=self.movie.id,
            quality="1080p",
            url="https://dl.example.com/movie.mkv",
            is_vip=False,
        )

    def test_movie_detail_cache_hit_uses_zero_queries_and_isolates_access_tiers(self):
        # اولین درخواست (anon): کش را پر می‌کند و لینک دانلود مخفی است
        res_anon = self.client.get(f"/api/v1/movies/{self.movie.slug}/")
        self.assertEqual(res_anon.status_code, 200)
        self.assertIsNone(res_anon.data["downloads"][0]["url"])

        # درخواست دوم (anon): باید از کش و با ۰ کوئری SQL برگردد
        with CaptureQueriesContext(connection) as ctx:
            res_cached = self.client.get(f"/api/v1/movies/{self.movie.slug}/")
        self.assertEqual(res_cached.status_code, 200)
        self.assertEqual(len(ctx), 0)

        # کاربر عادی لاگین‌شده: باید کش جداگانه (tier:auth) بگیرد و لینک غیر VIP را ببیند
        user = User.objects.create_user(
            username="authuser", email="auth@test.ir", password="Str0ng!Pass123"
        )
        self.client.force_authenticate(user=user)
        res_auth = self.client.get(f"/api/v1/movies/{self.movie.slug}/")
        self.assertEqual(res_auth.status_code, 200)
        self.assertEqual(res_auth.data["downloads"][0]["url"], "https://dl.example.com/movie.mkv")

    def test_my_list_ids_executes_two_queries(self):
        from apps.accounts.selectors import get_my_list_ids

        user = User.objects.create_user(
            username="listuser", email="list@test.ir", password="Str0ng!Pass123"
        )
        with CaptureQueriesContext(connection) as ctx:
            ids = get_my_list_ids(user)
        self.assertEqual(len(ctx), 2)
        self.assertEqual(set(ids.keys()), {"favorite", "watchlist", "watched"})

