from django.db.models import Count, Prefetch

from apps.genres.models import Genre
from apps.movies.models import Movie
from apps.series.models import Series


def get_public_genres_queryset(*, for_detail=False):
    qs = Genre.objects.filter(is_active=True).order_by("name")
    if for_detail:
        active_movies = (
            Movie.objects.filter(is_active=True)
            .only(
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
            .order_by("-release_date", "-id")
        )
        active_series = (
            Series.objects.filter(is_active=True)
            .only(
                "id",
                "title",
                "original_title",
                "slug",
                "poster_url",
                "backdrop_url",
                "start_date",
                "imdb_rating",
                "description",
            )
            .prefetch_related("genres")
            .order_by("-start_date", "-id")
        )
        return qs.prefetch_related(
            Prefetch("movies", queryset=active_movies),
            Prefetch("series", queryset=active_series),
        )
    return qs


def get_admin_genres_queryset():
    return (
        Genre.objects.all()
        .order_by("name")
        .annotate(
            movies_count=Count("movies", distinct=True),
            series_count=Count("series", distinct=True),
        )
    )
