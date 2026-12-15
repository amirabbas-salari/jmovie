from django.contrib.auth import get_user_model
from django.contrib.contenttypes.models import ContentType
from django.test import TestCase

from apps.comments.models import Comment
from apps.movies.models import Movie

User = get_user_model()


class CommentModelTest(TestCase):
    def test_comment_str(self):
        user = User.objects.create_user(username="u1", email="u1@test.ir", password="Str0ng!Pass123")
        movie = Movie.objects.create(title="M", imdb_id="tt0000401", runtime=90)
        c = Comment.objects.create(
            user=user,
            text="عالی بود",
            content_type=ContentType.objects.get_for_model(Movie),
            object_id=movie.id,
        )
        self.assertIn("u1", str(c))
