from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase

from apps.comments.models import Comment
from apps.comments.services import approve_comment, bulk_moderate_comments, reject_comment
from apps.movies.models import Movie

User = get_user_model()


class CommentServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="u2", email="u2@test.ir", password="Str0ng!Pass123")
        self.movie = Movie.objects.create(title="M2", imdb_id="tt0000402", runtime=90)
        self.ct = ContentType.objects.get_for_model(Movie)

    def test_approve_reject_and_bulk_moderate(self):
        c1 = Comment.objects.create(user=self.user, text="c1", content_type=self.ct, object_id=self.movie.id)
        c2 = Comment.objects.create(user=self.user, text="c2", content_type=self.ct, object_id=self.movie.id)
        approve_comment(c1)
        self.assertTrue(c1.is_approved)
        reject_comment(c1)
        self.assertFalse(c1.is_active)
        updated = bulk_moderate_comments([c1.id, c2.id], action="approve")
        self.assertEqual(updated, 2)
