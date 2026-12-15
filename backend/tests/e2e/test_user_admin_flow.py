from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase
from rest_framework.test import APIClient

from apps.ai.models import MovieRequest
from apps.movies.models import Movie
from core.models import SupportMessage

User = get_user_model()


class UserAndAdminE2EFlowTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_superuser(
            username="e2eadmin", email="e2eadmin@test.ir", password="Str0ng!Pass123"
        )

    def test_end_to_end_user_register_login_list_comment_support_and_admin_moderation(self):
        # 1. Register user
        reg = self.client.post(
            "/api/v1/auth/register/",
            {
                "username": "e2euser",
                "email": "e2e@test.ir",
                "password": "Str0ng!Pass123",
                "password2": "Str0ng!Pass123",
            },
            format="json",
        )
        self.assertEqual(reg.status_code, 201)

        # 2. Obtain JWT token & verify /api/v1/auth/me/
        tok = self.client.post(
            "/api/v1/auth/token/",
            {"username": "e2euser", "password": "Str0ng!Pass123"},
            format="json",
        )
        self.assertEqual(tok.status_code, 200)
        access = tok.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        me = self.client.get("/api/v1/auth/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.data["username"], "e2euser")

        # 3. Admin creates movie
        self.client.credentials()
        self.client.force_authenticate(self.admin)
        created_movie = self.client.post(
            "/api/v1/admin/movies/",
            {
                "title": "فیلم تست انتها به انتها",
                "imdb_id": "tt0009991",
                "runtime": 120,
                "is_active": True,
            },
            format="json",
        )
        self.assertEqual(created_movie.status_code, 201)
        movie_id = created_movie.data["id"]

        # 4. User submits comment + support report
        user_obj = User.objects.get(username="e2euser")
        self.client.force_authenticate(user_obj)
        movie_ct = ContentType.objects.get_for_model(Movie)
        comment_res = self.client.post(
            "/api/v1/comments/",
            {"content_type": movie_ct.id, "object_id": movie_id, "text": "عالی بود!"},
            format="json",
        )
        self.assertEqual(comment_res.status_code, 201)
        comment_id = comment_res.data["id"]

        support_res = self.client.post(
            "/api/v1/support/messages/",
            {"category": "report", "message": "گزارش تست", "subject": "لینک"},
            format="json",
        )
        self.assertEqual(support_res.status_code, 201)

        # 5. Admin checks health, dashboard, bulk-moderates comment, marks support read, reviews movie requests
        MovieRequest.objects.create(title="Requested Film", media_type="movie")
        self.client.force_authenticate(self.admin)
        health = self.client.get("/api/v1/admin/system/health/")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.data["status"], "ok")

        dash = self.client.get("/api/v1/admin/dashboard/")
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.data["stats"]["support_pending"], 1)
        self.assertEqual(dash.data["stats"]["movie_requests_pending"], 1)

        bulk_mod = self.client.post(
            "/api/v1/admin/comments/bulk-moderate/",
            {"ids": [comment_id], "action": "approve"},
            format="json",
        )
        self.assertEqual(bulk_mod.status_code, 200)
        self.assertEqual(bulk_mod.data["updated"], 1)

        sup_id = SupportMessage.objects.first().id
        mark = self.client.post(f"/api/v1/admin/support/{sup_id}/mark-read/")
        self.assertEqual(mark.status_code, 200)
        self.assertTrue(mark.data["is_read"])

        req_list = self.client.get("/api/v1/admin/movie-requests/")
        self.assertEqual(req_list.status_code, 200)
        self.assertEqual(req_list.data["count"], 1)
