from django.db.models import Q

from apps.movies.models import Movie
from apps.people.models import Person
from apps.series.models import Series

GLOBAL_SEARCH_LIMIT = 10
MEDIA_SEARCH_LIMIT = 50


def search_movies(query: str, *, limit: int = MEDIA_SEARCH_LIMIT):
    q = (query or "").strip()
    if not q:
        return Movie.objects.none()
    return (
        Movie.objects.filter(
            Q(is_active=True),
            Q(title__icontains=q) | Q(original_title__icontains=q) | Q(imdb_id__icontains=q),
        )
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
        .prefetch_related("genres")[:limit]
    )


def search_series(query: str, *, limit: int = MEDIA_SEARCH_LIMIT):
    q = (query or "").strip()
    if not q:
        return Series.objects.none()
    return (
        Series.objects.filter(
            Q(is_active=True),
            Q(title__icontains=q) | Q(original_title__icontains=q) | Q(imdb_id__icontains=q),
        )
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
        .prefetch_related("genres")[:limit]
    )


def search_people(query: str, *, limit: int = GLOBAL_SEARCH_LIMIT):
    q = (query or "").strip()
    if not q:
        return Person.objects.none()
    return Person.objects.filter(Q(name__icontains=q) | Q(original_name__icontains=q)).only(
        "id",
        "tmdb_id",
        "name",
        "original_name",
        "slug",
        "profile_image",
        "profile_image_url",
        "popularity",
    )[:limit]


def global_search(query: str):
    q = (query or "").strip()
    if not q:
        return {"movies": [], "series": [], "people": []}
    return {
        "movies": search_movies(q, limit=GLOBAL_SEARCH_LIMIT),
        "series": search_series(q, limit=GLOBAL_SEARCH_LIMIT),
        "people": search_people(q, limit=GLOBAL_SEARCH_LIMIT),
    }
