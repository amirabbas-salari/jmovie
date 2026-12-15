from django.contrib.contenttypes.models import ContentType
from django.db.models import Exists, OuterRef, Prefetch

from apps.downloads.models import Download
from apps.movies.models import Movie, MovieCast


def get_public_movies_queryset(*, for_detail=False):
    qs = Movie.objects.filter(is_active=True)
    if not for_detail:
        return (
            qs.only(
                "id",
                "title",
                "original_title",
                "year",
                "description",
                "runtime",
                "imdb_rating",
                "slug",
                "poster_url",
                "backdrop_url",
                "country",
                "release_date",
            )
            .prefetch_related("genres")
            .distinct()
        )
    return qs.prefetch_related(
        "genres",
        "gallery",
        Prefetch(
            "movie_cast",
            queryset=MovieCast.objects.select_related("person").order_by("id"),
        ),
        "downloads",
    ).distinct()


def get_admin_movies_queryset(*, action="list", is_active=None):
    qs = Movie.objects.all().order_by("-updated_at")
    if action == "list":
        qs = qs.prefetch_related("genres").only(
            "id", "title", "original_title", "slug", "year", "release_date",
            "imdb_rating", "imdb_id", "tmdb_id", "views", "is_active",
            "poster", "poster_url", "updated_at",
        )
    elif action == "retrieve":
        qs = qs.prefetch_related(
            "genres",
            "gallery",
            "downloads",
            Prefetch(
                "movie_cast",
                queryset=MovieCast.objects.select_related("person").order_by("id"),
            ),
        )
    if is_active in ("true", "false"):
        qs = qs.filter(is_active=is_active == "true")
    return qs


def get_movies_without_downloads_queryset():
    ct = ContentType.objects.get_for_model(Movie)
    return Movie.objects.exclude(
        Exists(Download.objects.filter(content_type=ct, object_id=OuterRef("pk")))
    )
