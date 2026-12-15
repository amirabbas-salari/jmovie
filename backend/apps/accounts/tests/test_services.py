from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts.services import toggle_my_list_item, toggle_user_active
from apps.movies.models import Movie

User = get_user_model()


class AccountServiceTest(TestCase):
    def test_toggle_list_and_active_service(self):
        user = User.objects.create_user(username="svc", email="svc@test.ir", password="Str0ng!Pass123")
        movie = Movie.objects.create(title="M", imdb_id="tt0000501", runtime=90)
        res = toggle_my_list_item(user=user, media_type="movie", list_name="favorite", media_id=movie.id)
        self.assertTrue(res["active"])
        toggle_user_active(user)
        user.refresh_from_db()
        self.assertFalse(user.is_active)
