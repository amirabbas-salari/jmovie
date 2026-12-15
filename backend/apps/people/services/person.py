from apps.people.models import Person


def resolve_or_create_person(item):
    tmdb_id = item.get("tmdb_id")
    name = item.get("name") or ""
    if tmdb_id:
        person, _ = Person.objects.get_or_create(
            tmdb_id=str(tmdb_id),
            defaults={"name": name or str(tmdb_id)},
        )
        return person
    if name:
        return Person.objects.filter(name=name).first()
    return None
