from django.utils.text import slugify

from apps.genres.models import Genre


def unique_genre_slug(name, tmdb_id=None):
    base = slugify(name) or (f"tmdb-{tmdb_id}" if tmdb_id else "genre")
    slug = base
    n = 2
    while Genre.objects.filter(slug=slug).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug


def resolve_or_create_genre(item):
    """یافتن یا ساخت ژانر بر اساس tmdb_id یا نام (برای ایمپورت و TMDB)."""
    tmdb_id = item.get("tmdb_id") if isinstance(item, dict) else None
    name = (item.get("name") if isinstance(item, dict) else str(item)) or ""
    if tmdb_id:
        genre, _ = Genre.objects.get_or_create(
            tmdb_id=tmdb_id,
            defaults={"name": name or f"ژانر {tmdb_id}", "slug": unique_genre_slug(name, tmdb_id)},
        )
        return genre
    if not name:
        return None
    genre = Genre.objects.filter(name=name).first()
    if genre is None:
        genre = Genre.objects.create(name=name, slug=unique_genre_slug(name))
    return genre
