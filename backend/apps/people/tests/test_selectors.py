from django.test import TestCase

from apps.people.models import Person
from apps.people.selectors import get_public_people_queryset


class PersonSelectorTest(TestCase):
    def test_list_queryset_returns_people(self):
        Person.objects.create(tmdb_id="701", name="Actor A", popularity=9.5)
        self.assertEqual(get_public_people_queryset(for_detail=False).count(), 1)
