from django.db import transaction

from apps.movies.models import Movie, MovieCast, MovieGalleryImage


def sync_movie_cast(movie: Movie, items):
    MovieCast.objects.filter(movie=movie).delete()
    rows = [
        MovieCast(
            movie=movie,
            person=item["person"],
            role=item["role"],
            character_name=item.get("character_name", ""),
        )
        for item in items
    ]
    if rows:
        MovieCast.objects.bulk_create(rows)


def sync_movie_gallery(movie: Movie, items):
    MovieGalleryImage.objects.filter(movie=movie).delete()
    rows = [
        MovieGalleryImage(
            movie=movie,
            image_url=item.get("image_url") or None,
            caption=item.get("caption", ""),
            order=item.get("order", 0),
        )
        for item in items
    ]
    if rows:
        MovieGalleryImage.objects.bulk_create(rows)


@transaction.atomic
def create_movie(*, validated_data, genres=None, cast_items=None, gallery_items=None):
    movie = Movie.objects.create(**validated_data)
    if genres is not None:
        movie.genres.set(genres)
    if cast_items is not None:
        sync_movie_cast(movie, cast_items)
    if gallery_items is not None:
        sync_movie_gallery(movie, gallery_items)
    return movie


@transaction.atomic
def update_movie(instance: Movie, *, validated_data, genres=None, cast_items=None, gallery_items=None):
    for attr, value in validated_data.items():
        setattr(instance, attr, value)
    instance.save()
    if genres is not None:
        instance.genres.set(genres)
    if cast_items is not None:
        sync_movie_cast(instance, cast_items)
    if gallery_items is not None:
        sync_movie_gallery(instance, gallery_items)
    return instance


@transaction.atomic
def toggle_movie_active(movie: Movie) -> Movie:
    movie.is_active = not movie.is_active
    movie.save(update_fields=["is_active", "updated_at"])
    return movie
