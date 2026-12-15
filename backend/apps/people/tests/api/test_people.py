from django.test import TestCase
from rest_framework.test import APIClient

from apps.people.models import Person


class PersonAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.person = Person.objects.create(tmdb_id="801", name="Actor B", slug="actor-b")

    def test_list_and_detail_people(self):
        res = self.client.get("/api/v1/people/")
        self.assertEqual(res.status_code, 200)
        detail = self.client.get("/api/v1/people/actor-b/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["name"], "Actor B")
