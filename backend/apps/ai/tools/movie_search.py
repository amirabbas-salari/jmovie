from django.db.models import Q

from apps.movies.models import Movie
from apps.series.models import Series


def search_local_movies(query: str):
    query = (query or "").strip()

    if not query:
        return {"movies": [], "series": []}

    movies = (
        Movie.objects.filter(
            Q(title__icontains=query)
            | Q(original_title__icontains=query)
            | Q(imdb_id__icontains=query)
        )
        .filter(is_active=True)[:10]
    )

    series = (
        Series.objects.filter(
            Q(title__icontains=query)
            | Q(original_title__icontains=query)
            | Q(imdb_id__icontains=query)
        )
        .filter(is_active=True)[:10]
    )

    return {
        "movies": [
            {
                "id": movie.id,
                "imdb_id": movie.imdb_id,
                "title": movie.title,
                "original_title": movie.original_title,
                "year": movie.year,
                "rating": float(movie.imdb_rating) if movie.imdb_rating is not None else None,
                "slug": movie.slug,
                "media_type": "movie",
                "url": f"/movie/{movie.slug}",
            }
            for movie in movies
        ],
        "series": [
            {
                "id": s.id,
                "imdb_id": s.imdb_id,
                "title": s.title,
                "original_title": s.original_title,
                "year": s.year,
                "rating": float(s.imdb_rating) if s.imdb_rating is not None else None,
                "slug": s.slug,
                "media_type": "series",
                "url": f"/series/{s.slug}",
            }
            for s in series
        ],
    }
