from apps.people.models import Person


def get_public_people_queryset(*, for_detail=False):
    if for_detail:
        return Person.objects.prefetch_related("images").order_by("-popularity", "id")
    return Person.objects.only(
        "id",
        "tmdb_id",
        "name",
        "original_name",
        "slug",
        "profile_image",
        "profile_image_url",
        "popularity",
    ).order_by("-popularity", "id")


def get_admin_people_queryset():
    return Person.objects.all().order_by("-popularity", "name")


def get_person_actor_movies(person, *, limit=40):
    from apps.movies.models import Movie, MovieCast

    return (
        Movie.objects.filter(
            movie_cast__person=person,
            movie_cast__role=MovieCast.ROLE_ACTOR,
            is_active=True,
        )
        .distinct()
        .order_by("-release_date")
        .prefetch_related("genres")[:limit]
    )
