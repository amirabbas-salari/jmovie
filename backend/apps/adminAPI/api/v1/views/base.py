from django.contrib.contenttypes.models import ContentType
from django.db.models import Exists, OuterRef
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response

from apps.adminAPI.models import AdminAuditLog
from apps.adminAPI.services import (
    bulk_record_deletes,
    extract_request_changes,
    get_client_ip,
    record_audit_log,
)
from apps.adminAPI.services import importexport as _importexport
from apps.downloads.models import Download
from core.pagination import AdminPageNumberPagination
from core.permissions import HasModelPermission


class AuditMixin:
    def _log(self, request, action_name, instance):
        changes = extract_request_changes(request) if action_name in ("create", "update") else {}
        record_audit_log(
            user=request.user,
            action=action_name,
            instance=instance,
            changes=changes,
            ip_address=get_client_ip(request),
        )

    def perform_create(self, serializer):
        instance = serializer.save()
        self._log(self.request, AdminAuditLog.ACTION_CREATE, instance)

    def perform_update(self, serializer):
        instance = serializer.save()
        self._log(self.request, AdminAuditLog.ACTION_UPDATE, instance)

    def perform_destroy(self, instance):
        self._log(self.request, AdminAuditLog.ACTION_DELETE, instance)
        super().perform_destroy(instance)


class AdminModelViewSet(AuditMixin, viewsets.ModelViewSet):
    permission_classes = [HasModelPermission]
    pagination_class = AdminPageNumberPagination
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    lookup_field = "id"

    def get_serializer_class(self):
        list_serializer = getattr(self, "list_serializer_class", None)
        if self.action == "list" and list_serializer is not None:
            return list_serializer
        return super().get_serializer_class()


class MediaBulkActionsMixin:
    media_is_series = False

    def _without_downloads_qs(self):
        model = self.queryset.model
        qs = self.queryset.all()

        def ct_of(m):
            return ContentType.objects.get_for_model(m)

        qs = qs.exclude(
            Exists(
                Download.objects.filter(content_type=ct_of(model), object_id=OuterRef("pk"))
            )
        )

        if self.media_is_series:
            from apps.series.models import Episode, Season

            qs = qs.exclude(
                Exists(
                    Episode.objects.filter(
                        season__series=OuterRef("pk"),
                        pk__in=Download.objects.filter(content_type=ct_of(Episode)).values(
                            "object_id"
                        ),
                    )
                )
            )
            qs = qs.exclude(
                Exists(
                    Season.objects.filter(
                        series=OuterRef("pk"),
                        pk__in=Download.objects.filter(content_type=ct_of(Season)).values(
                            "object_id"
                        ),
                    )
                )
            )

        return qs

    def _bulk_log_deletes(self, request, rows):
        bulk_record_deletes(
            user=request.user,
            model_label=self.queryset.model._meta.label_lower,
            rows=rows,
            ip_address=get_client_ip(request),
        )

    @action(detail=False, methods=["post"], url_path="bulk-delete")
    def bulk_delete(self, request):
        ids = request.data.get("ids")
        if not isinstance(ids, list) or not ids:
            return Response(
                {"ids": "فهرست آیدی‌ها (ids) لازم است."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        rows = list(self.queryset.filter(id__in=ids).values_list("id", "title"))
        self._bulk_log_deletes(request, rows)
        self.queryset.filter(id__in=[r[0] for r in rows]).delete()
        return Response({"deleted": len(rows)})

    @action(detail=False, methods=["get"], url_path="without-downloads-count")
    def without_downloads_count(self, request):
        return Response({"count": self._without_downloads_qs().count()})

    @action(detail=False, methods=["get"], url_path="without-downloads")
    def without_downloads(self, request):
        qs = self._without_downloads_qs()
        if self.media_is_series:
            rows = list(qs.values("id", "title", "original_title", "start_date")[:501])

            def to_item(row):
                return {
                    "id": row["id"],
                    "title": row["title"],
                    "original_title": row["original_title"] or "",
                    "year": row["start_date"].year if row["start_date"] else None,
                }
        else:
            rows = list(qs.values("id", "title", "original_title", "year")[:501])

            def to_item(row):
                return {
                    "id": row["id"],
                    "title": row["title"],
                    "original_title": row["original_title"] or "",
                    "year": row["year"],
                }

        if len(rows) <= 500:
            total = len(rows)
        else:
            total = qs.count()
            rows = rows[:500]
        return Response({"count": total, "results": [to_item(r) for r in rows]})

    @action(detail=False, methods=["post"], url_path="purge-without-downloads")
    def purge_without_downloads(self, request):
        rows = list(self._without_downloads_qs().values_list("id", "title"))
        self._bulk_log_deletes(request, rows)
        if rows:
            self.queryset.filter(id__in=[r[0] for r in rows]).delete()
        return Response({"deleted": len(rows)})


class MediaImportExportMixin:
    media_is_series = False

    @action(detail=False, methods=["get"], url_path="export")
    def export_json(self, request):
        qs = self.queryset.all()
        ids_param = request.query_params.get("ids")
        if ids_param:
            ids = [int(x) for x in ids_param.split(",") if x.strip().isdigit()]
            qs = qs.filter(id__in=ids)
        ie = _importexport
        if self.media_is_series:
            qs = qs.prefetch_related("genres", "gallery", "cast__person", "seasons__episodes")
            items = [ie.export_series(s) for s in qs]
            media_type = "series"
        else:
            qs = qs.prefetch_related("genres", "gallery", "movie_cast__person")
            items = [ie.export_movie(m) for m in qs]
            media_type = "movie"
        return Response(
            {
                "type": media_type,
                "version": ie.EXPORT_VERSION,
                "count": len(items),
                "items": items,
            }
        )

    @action(detail=False, methods=["post"], url_path="import")
    def import_json(self, request):
        ie = _importexport
        items = ie.extract_items(request.data)
        if items is None:
            return Response(
                {
                    "detail": "فرمت JSON معتبر نیست؛ یک لیست از آیتم‌ها یا آبجکتی با کلید items بفرستید."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        importer = ie.import_series_item if self.media_is_series else ie.import_movie_item
        created = updated = 0
        errors = []
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                errors.append({"index": index, "error": "آیتم باید یک آبجکت JSON باشد."})
                continue
            try:
                obj, was_created = importer(item)
            except Exception as exc:
                errors.append(
                    {
                        "index": index,
                        "imdb_id": item.get("imdb_id"),
                        "error": str(exc)[:300],
                    }
                )
                continue
            if was_created:
                created += 1
            else:
                updated += 1
            record_audit_log(
                user=request.user,
                action=(
                    AdminAuditLog.ACTION_CREATE if was_created else AdminAuditLog.ACTION_UPDATE
                ),
                instance=obj,
                changes={"source": "json-import"},
                ip_address=get_client_ip(request),
            )
        return Response(
            {
                "created": created,
                "updated": updated,
                "skipped": len(errors),
                "errors": errors,
            }
        )
