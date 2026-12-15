from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase

from apps.comments.models import Comment
from apps.comments.selectors import get_admin_comments_queryset, get_public_comments_queryset
from apps.movies.models import Movie

User = get_user_model()


class CommentSelectorTest(TestCase):
    def test_pending_filter_in_admin_selector(self):
        user = User.objects.create_user(username="u3", email="u3@test.ir", password="Str0ng!Pass123")
        movie = Movie.objects.create(title="M3", imdb_id="tt0000403", runtime=90)
        ct = ContentType.objects.get_for_model(Movie)
        Comment.objects.create(user=user, text="pending", content_type=ct, object_id=movie.id)
        self.assertEqual(get_public_comments_queryset().count(), 0)
        self.assertEqual(get_admin_comments_queryset(status_param="pending").count(), 1)
