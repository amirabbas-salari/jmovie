from django.test import TestCase

from apps.adminAPI.models import AdminAuditLog


class AdminAuditLogModelTest(TestCase):
    def test_audit_log_str(self):
        log = AdminAuditLog.objects.create(
            username="admin",
            action=AdminAuditLog.ACTION_CREATE,
            model_label="movies.movie",
            object_id="1",
            object_repr="Test Movie",
        )
        self.assertIn("admin", str(log))
