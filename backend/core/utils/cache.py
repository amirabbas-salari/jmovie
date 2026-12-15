from django.core.cache import cache

CACHE_VERSION = "v1"


def _tier_suffix(access):
    if isinstance(access, str):
        return access
    return "vip" if access else "anon"


def movie_detail_cache_key(slug, access):
    return f"{CACHE_VERSION}:movie:detail:{slug}:tier:{_tier_suffix(access)}"


def series_detail_cache_key(slug, access):
    return f"{CACHE_VERSION}:series:detail:{slug}:tier:{_tier_suffix(access)}"


def invalidate_movie_detail_cache(slug):
    if not slug:
        return
    for tier in ("anon", "auth", "vip"):
        cache.delete(movie_detail_cache_key(slug, tier))


def invalidate_series_detail_cache(slug):
    if not slug:
        return
    for tier in ("anon", "auth", "vip"):
        cache.delete(series_detail_cache_key(slug, tier))
