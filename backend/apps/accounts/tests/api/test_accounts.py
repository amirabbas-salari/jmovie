from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import MovieUserStatus, SeriesUserStatus
from apps.movies.models import Movie
from apps.series.models import Series

User = get_user_model()


class MyListsApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="ali", email="ali@example.com", password="Str0ng!Pass"
        )
        self.other = User.objects.create_user(
            username="sara", email="sara@example.com", password="Str0ng!Pass"
        )
        self.movie = Movie.objects.create(
            imdb_id="tt0000001", title="فیلم تست", original_title="Test Movie", runtime=100,
        )
        self.series = Series.objects.create(
            imdb_id="tt0000002", title="سریال تست", original_title="Test Series",
        )

    def toggle(self, **payload):
        return self.client.post("/api/v1/accounts/my-lists/toggle/", payload, format="json")

    def test_toggle_requires_auth(self):
        res = self.toggle(media_type="movie", media_id=self.movie.id, list="favorite")
        self.assertEqual(res.status_code, 401)

    def test_toggle_favorite_movie_on_and_off(self):
        self.client.force_authenticate(self.user)
        res = self.toggle(media_type="movie", media_id=self.movie.id, list="favorite")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data["active"])
        self.assertTrue(
            MovieUserStatus.objects.filter(
                user=self.user, movie=self.movie, status="favorite"
            ).exists()
        )
        res = self.toggle(media_type="movie", media_id=self.movie.id, list="favorite")
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.data["active"])
        self.assertFalse(MovieUserStatus.objects.filter(user=self.user).exists())

    def test_toggle_series_watchlist(self):
        self.client.force_authenticate(self.user)
        res = self.toggle(media_type="series", media_id=self.series.id, list="watchlist")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data["active"])
        self.assertTrue(
            SeriesUserStatus.objects.filter(
                user=self.user, series=self.series, status="watch_later"
            ).exists()
        )

    def test_toggle_validation(self):
        self.client.force_authenticate(self.user)
        self.assertEqual(
            self.toggle(media_type="movie", media_id=self.movie.id, list="nope").status_code, 400
        )
        self.assertEqual(
            self.toggle(media_type="book", media_id=1, list="favorite").status_code, 400
        )
        self.assertEqual(
            self.toggle(media_type="movie", media_id=99999, list="favorite").status_code, 404
        )

    def test_my_lists_returns_media_and_is_isolated(self):
        self.client.force_authenticate(self.user)
        self.toggle(media_type="movie", media_id=self.movie.id, list="favorite")
        self.toggle(media_type="series", media_id=self.series.id, list="watchlist")

        res = self.client.get("/api/v1/accounts/my-lists/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.data["favorite"]), 1)
        self.assertEqual(res.data["favorite"][0]["media_type"], "movie")
        self.assertEqual(res.data["favorite"][0]["media"]["title"], "فیلم تست")
        self.assertEqual(len(res.data["watchlist"]), 1)
        self.assertEqual(res.data["watchlist"][0]["media_type"], "series")
        self.assertEqual(res.data["watched"], [])

        self.client.force_authenticate(self.other)
        res = self.client.get("/api/v1/accounts/my-lists/")
        self.assertEqual(res.data["favorite"], [])
        self.assertEqual(res.data["watchlist"], [])

    def test_ids_endpoint(self):
        self.client.force_authenticate(self.user)
        self.toggle(media_type="series", media_id=self.series.id, list="favorite")
        res = self.client.get("/api/v1/accounts/my-lists/ids/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["favorite"]["series"], [self.series.id])
        self.assertEqual(res.data["favorite"]["movie"], [])


class AuthErrorMessagesTest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username="authuser", email="auth@test.ir", password="Str0ng!Pass123"
        )

    def test_login_wrong_password_returns_persian_error(self):
        res = self.client.post(
            "/api/v1/auth/token/",
            {"username": "authuser", "password": "wrong-pass"},
            format="json",
        )
        self.assertEqual(res.status_code, 401)
        self.assertIn("اشتباه", res.data["detail"])

    def test_login_unknown_user_returns_same_persian_error(self):
        res = self.client.post(
            "/api/v1/auth/token/",
            {"username": "no_such_user", "password": "whatever1"},
            format="json",
        )
        self.assertEqual(res.status_code, 401)
        self.assertIn("اشتباه", res.data["detail"])

    def test_login_success_returns_tokens(self):
        res = self.client.post(
            "/api/v1/auth/token/",
            {"username": "authuser", "password": "Str0ng!Pass123"},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)

    def test_v1_me_endpoint_returns_profile(self):
        self.client.force_authenticate(self.user)
        res = self.client.get("/api/v1/auth/me/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.data["username"], "authuser")

    def test_register_duplicate_username_persian_error(self):
        res = self.client.post("/api/v1/auth/register/", {
            "username": "authuser", "email": "new@test.ir",
            "password": "Str0ng!Pass123", "password2": "Str0ng!Pass123",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("قبلاً ثبت شده", str(res.data["username"][0]))

    def test_register_duplicate_email_persian_error(self):
        res = self.client.post("/api/v1/auth/register/", {
            "username": "another", "email": "auth@test.ir",
            "password": "Str0ng!Pass123", "password2": "Str0ng!Pass123",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("قبلاً ثبت شده", str(res.data["email"][0]))

    def test_register_weak_password_persian_error(self):
        res = self.client.post("/api/v1/auth/register/", {
            "username": "weakuser", "email": "weak@test.ir",
            "password": "123", "password2": "123",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("کوتاه", str(res.data["password"][0]))

    def test_register_password_mismatch_persian_error(self):
        res = self.client.post("/api/v1/auth/register/", {
            "username": "mismatch", "email": "mm@test.ir",
            "password": "Str0ng!Pass123", "password2": "Str0ng!Pass124",
        }, format="json")
        self.assertEqual(res.status_code, 400)
        self.assertIn("مطابقت", str(res.data["password2"][0]))

    def test_register_success(self):
        res = self.client.post("/api/v1/auth/register/", {
            "username": "newuser", "email": "new2@test.ir",
            "password": "Str0ng!Pass123", "password2": "Str0ng!Pass123",
        }, format="json")
        self.assertEqual(res.status_code, 201)
        self.assertTrue(User.objects.filter(username="newuser").exists())

    def test_logout_blacklists_refresh_token(self):
        tok = self.client.post(
            "/api/v1/auth/token/",
            {"username": "authuser", "password": "Str0ng!Pass123"},
            format="json",
        )
        self.assertEqual(tok.status_code, 200)
        access = tok.data["access"]
        refresh = tok.data["refresh"]

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
        logout_res = self.client.post("/api/v1/auth/logout/", {"refresh": refresh}, format="json")
        self.assertEqual(logout_res.status_code, 200)

        refresh_res = self.client.post("/api/v1/auth/token/refresh/", {"refresh": refresh}, format="json")
        self.assertEqual(refresh_res.status_code, 401)

    def test_custom_user_list_items_flat_and_nested_isolation(self):
        from django.contrib.contenttypes.models import ContentType

        from apps.accounts.models import UserList

        other = User.objects.create_user(
            username="other_list_user", email="other@test.ir", password="Str0ng!Pass123"
        )
        movie = Movie.objects.create(title="List Movie", imdb_id="tt0000911", runtime=95)
        ct = ContentType.objects.get_for_model(Movie)
        my_list = UserList.objects.create(user=self.user, title="My Favs")
        other_list = UserList.objects.create(user=other, title="Other Favs")

        self.client.force_authenticate(self.user)
        nested = self.client.post(
            f"/api/v1/accounts/lists/{my_list.id}/items/",
            {"content_type": ct.id, "object_id": movie.id},
            format="json",
        )
        self.assertEqual(nested.status_code, 201)

        movie2 = Movie.objects.create(title="List Movie 2", imdb_id="tt0000912", runtime=95)
        flat = self.client.post(
            "/api/v1/accounts/list-items/",
            {"user_list": my_list.id, "content_type": ct.id, "object_id": movie2.id},
            format="json",
        )
        self.assertEqual(flat.status_code, 201)

        forbidden = self.client.post(
            "/api/v1/accounts/list-items/",
            {"user_list": other_list.id, "content_type": ct.id, "object_id": movie.id},
            format="json",
        )
        self.assertEqual(forbidden.status_code, 400)
