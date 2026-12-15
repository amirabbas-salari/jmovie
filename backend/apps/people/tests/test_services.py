from django.test import TestCase

from apps.people.services import resolve_or_create_person


class PersonServiceTest(TestCase):
    def test_resolve_or_create_person_by_tmdb_id(self):
        p1 = resolve_or_create_person({"tmdb_id": "555", "name": "Cillian Murphy"})
        p2 = resolve_or_create_person({"tmdb_id": "555", "name": "Cillian Murphy"})
        self.assertEqual(p1.id, p2.id)
