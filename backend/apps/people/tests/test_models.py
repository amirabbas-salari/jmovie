import datetime

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.people.models import Person


class PersonModelTest(TestCase):
    def test_unique_slug_collision_handled(self):
        p1 = Person.objects.create(tmdb_id="1001", name="John Doe")
        p2 = Person.objects.create(tmdb_id="1002", name="John Doe")
        self.assertEqual(p1.slug, "john-doe")
        self.assertEqual(p2.slug, "john-doe-2")

    def test_death_before_birth_raises_validation_error(self):
        with self.assertRaises(ValidationError):
            Person.objects.create(
                tmdb_id="1003",
                name="Bad Dates",
                birth_date=datetime.date(2000, 1, 1),
                death_date=datetime.date(1999, 1, 1),
            )
