from django.test import TestCase

from apps.collection.models import Collection
from apps.collection.selectors import get_public_collections_queryset


class CollectionSelectorTest(TestCase):
    def test_active_only_filter(self):
        Collection.objects.create(title="Active", slug="active", is_active=True)
        Collection.objects.create(title="Hidden", slug="hidden", is_active=False)
        self.assertEqual(get_public_collections_queryset(active_only=True).count(), 1)
