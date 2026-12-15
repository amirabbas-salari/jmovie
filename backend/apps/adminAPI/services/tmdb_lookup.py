from django.conf import settings

from apps.genres.models import Genre
from apps.people.models import Person

TMDB_GALLERY_LIMIT = 5


def _tmdb_img(path, size):
    base = getattr(settings, "TMDB_IMAGE_BASE_URL", "https://image.tmdb.org/t/p/")
    return f"{base}{size}{path}" if path else ""


def _tmdb_gallery_images(data):
    images = data.get("images") or {}
    pool = images.get("backdrops") or images.get("posters") or []
    pool = sorted(pool, key=lambda im: (im.get("vote_average") or 0), reverse=True)
    return [
        _tmdb_img(im.get("file_path"), "w1280")
        for im in pool[:TMDB_GALLERY_LIMIT]
        if im.get("file_path")
    ]


def normalize_tmdb_payload(media_type: str, data: dict, en_data: dict | None = None) -> dict:
    is_movie = media_type == "movie"
    en_data = en_data or {}
    credits = data.get("credits") or {}
    cast_items = []
    seen = set()

    def _person_item(person, role, character=""):
        key = (person.get("id"), role)
        if not person.get("id") or key in seen:
            return
        seen.add(key)
        local = Person.objects.filter(tmdb_id=str(person["id"])).first()
        cast_items.append(
            {
                "tmdb_id": str(person["id"]),
                "name": person.get("name") or "",
                "role": role,
                "character_name": character or "",
                "profile_image_url": _tmdb_img(person.get("profile_path"), "w185"),
                "local_id": local.id if local else None,
            }
        )

    for member in (credits.get("cast") or [])[:12]:
        _person_item(member, "actor", member.get("character") or "")
    for member in credits.get("crew") or []:
        if member.get("job") == "Director":
            _person_item(member, "director")
        elif member.get("department") == "Writing" and member.get("job") in (
            "Writer",
            "Screenplay",
            "Novel",
        ):
            _person_item(member, "writer")

    genre_items = []
    for genre in data.get("genres") or []:
        local = Genre.objects.filter(tmdb_id=genre.get("id")).first()
        genre_items.append(
            {
                "tmdb_id": genre.get("id"),
                "name": genre.get("name") or "",
                "local_id": local.id if local else None,
            }
        )

    countries = data.get("production_countries") or []
    runtime = data.get("runtime")
    if not is_movie:
        run_times = data.get("episode_run_time") or []
        runtime = run_times[0] if run_times else None

    return {
        "type": media_type,
        "tmdb_id": data.get("id"),
        "imdb_id": (data.get("external_ids") or {}).get("imdb_id") or data.get("imdb_id") or "",
        "title": (data.get("title") if is_movie else data.get("name")) or "",
        "original_title": (
            (en_data.get("title") if is_movie else en_data.get("name"))
            or (data.get("original_title") if is_movie else data.get("original_name"))
            or ""
        ),
        "description": data.get("overview") or "",
        "release_date": (data.get("release_date") if is_movie else data.get("first_air_date")) or "",
        "start_date": "" if is_movie else (data.get("first_air_date") or ""),
        "end_date": "" if is_movie else (data.get("last_air_date") or ""),
        "runtime": runtime,
        "imdb_rating": round(float(data["vote_average"]), 1) if data.get("vote_average") else None,
        "imdb_votes": data.get("vote_count") or 0,
        "poster_url": _tmdb_img(en_data.get("poster_path") or data.get("poster_path"), "w500"),
        "backdrop_url": _tmdb_img(
            en_data.get("backdrop_path") or data.get("backdrop_path"), "w1280"
        ),
        "gallery_images": _tmdb_gallery_images(data),
        "country": countries[0].get("name", "") if countries else "",
        "number_of_seasons": data.get("number_of_seasons"),
        "number_of_episodes": data.get("number_of_episodes"),
        "is_ended": (data.get("status") == "Ended") if not is_movie else None,
        "genres": genre_items,
        "cast": cast_items,
    }
