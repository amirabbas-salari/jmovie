from django.test import TestCase

from apps.collection.models import Collection


class CollectionServiceTest(TestCase):
    def test_collection_order_default(self):
        col = Collection.objects.create(title="Curated")
        self.assertEqual(col.order, 0)
