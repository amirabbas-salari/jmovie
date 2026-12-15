from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.accounts.selectors import get_admin_users_queryset, get_my_list_ids
from apps.accounts.services import toggle_my_list_item
from apps.movies.models import Movie

User = get_user_model()


class AccountSelectorTest(TestCase):
    def test_my_list_ids_and_admin_role_filter(self):
        vip = User.objects.create_user(username="vip1", email="vip1@test.ir", password="Str0ng!Pass123", is_vip=True)
        movie = Movie.objects.create(title="M", imdb_id="tt0000502", runtime=90)
        toggle_my_list_item(user=vip, media_type="movie", list_name="watched", media_id=movie.id)
        ids = get_my_list_ids(vip)
        self.assertEqual(ids["watched"]["movie"], [movie.id])
        self.assertEqual(get_admin_users_queryset(role="vip").count(), 1)
