from apps.ai.models import MovieRequest


def create_movie_request(
    title: str,
    media_type: str,
    imdb_id: str | None = None,
    year: int | None = None,
    requested_by=None,
):
    title = (title or "").strip()

    if not title:
        return {"success": False, "error": "Title is required."}

    if media_type not in {"movie", "series"}:
        return {"success": False, "error": "media_type must be 'movie' or 'series'."}

    existing_request = MovieRequest.objects.filter(
        title__iexact=title,
        media_type=media_type,
        status="pending",
    ).first()

    if existing_request:
        return {
            "success": True,
            "created": False,
            "request_id": existing_request.id,
            "message": "A pending request for this title already exists.",
        }

    request_obj = MovieRequest.objects.create(
        title=title,
        media_type=media_type,
        imdb_id=imdb_id,
        year=year,
        requested_by=requested_by,
    )

    return {
        "success": True,
        "created": True,
        "request_id": request_obj.id,
        "title": request_obj.title,
        "media_type": request_obj.media_type,
        "status": request_obj.status,
    }
