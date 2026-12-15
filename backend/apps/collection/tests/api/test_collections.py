from django.test import TestCase
from rest_framework.test import APIClient

from apps.collection.models import Collection


class CollectionAPITest(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.col = Collection.objects.create(title="Best", slug="best", is_active=True)
        self.hidden = Collection.objects.create(title="Draft", slug="draft", is_active=False)

    def test_list_and_detail_collections_exclude_inactive(self):
        res = self.client.get("/api/v1/collections/")
        self.assertEqual(res.status_code, 200)
        slugs = [c["slug"] for c in res.data["results"]]
        self.assertEqual(slugs, ["best"])
        detail = self.client.get("/api/v1/collections/best/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.data["slug"], "best")
        self.assertEqual(self.client.get("/api/v1/collections/draft/").status_code, 404)
