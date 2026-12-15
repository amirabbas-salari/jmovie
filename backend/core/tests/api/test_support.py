from unittest.mock import patch

from django.core.cache import cache
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.movies.models import Movie
from apps.series.models import Series
from core.models import SupportMessage


class SupportMessageAPITest(TestCase):
    """فرم‌های صفحه‌ی حمایت: ثبت در دیتابیس + اعلان تلگرام/ایمیل."""

    def setUp(self):
        self.client = APIClient()

    def test_create_general_message_is_saved(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "general", "name": "تست", "email": "a@b.co",
            "subject": "سلام", "message": "متن پیام تست برای پشتیبانی",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["ok"], True)
        msg = SupportMessage.objects.get()
        self.assertEqual(msg.category, "general")
        self.assertEqual(msg.message, "متن پیام تست برای پشتیبانی")

    def test_v1_support_message_endpoint_works(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "general", "message": "پیام نسخه یک پشتیبانی",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["ok"], True)

    def test_report_message_saves_meta(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "report", "name": "", "email": "",
            "message": "لینک قسمت ۳ باز نمی‌شود",
            "meta": {"media_title": "سریال تست", "quality": "1080p"},
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(SupportMessage.objects.get().meta["quality"], "1080p")

    def test_short_message_is_rejected(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "general", "message": "کم",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(SupportMessage.objects.count(), 0)

    def test_invalid_email_is_rejected(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "general", "email": "not-an-email",
            "message": "متن پیام کافی طولانی",
        }, format="json")
        self.assertEqual(res.status_code, 400)

    def test_honeypot_is_silently_dropped(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "general", "message": "پیام اسپم بات‌ها",
            "website": "http://spam.example.com",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(SupportMessage.objects.count(), 0)

    @override_settings(TELEGRAM_BOT_TOKEN="tok123", TELEGRAM_CHAT_ID="42")
    def test_telegram_notification_sent_when_configured(self):
        with patch("core.utils.notify.requests.post") as mock_post:
            mock_post.return_value.status_code = 200
            res = self.client.post("/api/v1/support/messages/", {
                "category": "request", "name": "علی",
                "message": "لطفاً فیلم تست را اضافه کنید",
            }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertIn("telegram", res.data["delivered_via"])
        args, kwargs = mock_post.call_args
        self.assertIn("tok123", args[0])
        self.assertEqual(kwargs["json"]["chat_id"], "42")
        self.assertIn("درخواست فیلم/سریال", kwargs["json"]["text"])

    @override_settings(SUPPORT_NOTIFICATION_EMAIL="admin@example.com")
    def test_email_notification_sent_when_configured(self):
        with patch("core.utils.notify.send_mail") as mock_mail:
            res = self.client.post("/api/v1/support/messages/", {
                "category": "general", "name": "سارا",
                "message": "یک پیام برای تست ایمیل",
            }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertIn("email", res.data["delivered_via"])
        self.assertEqual(mock_mail.call_args.kwargs["recipient_list"], ["admin@example.com"])

    def test_no_notification_without_configuration(self):
        res = self.client.post("/api/v1/support/messages/", {
            "category": "general", "message": "پیام بدون هیچ اعلانی",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(res.data["delivered_via"], [])


class HealthCheckAPITest(TestCase):
    def test_health_endpoint_returns_ok_and_request_id(self):
        res = self.client.get("/api/v1/health/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["status"], "ok")
        self.assertTrue(res.headers.get("X-Request-ID"))


@override_settings(CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}})
class SeoEndpointsTest(TestCase):
    def setUp(self):
        cache.clear()
        Movie.objects.create(
            title="رستگاری در شاوشنک", slug="the-shawshank-redemption",
            imdb_id="tt0111161", runtime=142,
        )
        Series.objects.create(
            title="برکینگ بد", slug="breaking-bad", imdb_id="tt0903747",
        )

    def test_sitemap_contains_static_and_media_urls(self):
        res = self.client.get("/sitemap.xml")
        self.assertEqual(res.status_code, 200)
        self.assertIn("application/xml", res["Content-Type"])
        body = res.content.decode()
        self.assertIn("/movie/the-shawshank-redemption", body)
        self.assertIn("/series/breaking-bad", body)
        self.assertIn("/movies", body)
        self.assertIn("<lastmod>", body)

    def test_robots_points_to_sitemap_and_blocks_admin(self):
        res = self.client.get("/robots.txt")
        self.assertEqual(res.status_code, 200)
        body = res.content.decode()
        self.assertIn("Sitemap: ", body)
        self.assertIn("/sitemap.xml", body)
        self.assertIn("Disallow: /admin/", body)
