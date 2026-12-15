from datetime import timedelta

from django.utils import timezone
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.content_agent.api.v1.permissions import AgentWritePermission
from apps.content_agent.api.v1.serializers import (
    AgentImportedItemSerializer,
    AgentRunSerializer,
    AgentSettingsSerializer,
)
from apps.content_agent.models import AgentImportedItem, AgentRun
from apps.content_agent.selectors import (
    attach_draft_metrics,
    get_agent_settings,
    get_draft_status_counts,
    get_drafts_queryset,
    get_recent_runs,
)
from apps.content_agent.services import (
    AlreadyExists,
    AmbiguousImdb,
    ContentAgent,
    ImdbNotFound,
    normalize_imdb_id,
)
from apps.movies.models import Movie
from apps.series.models import Series
from core.permissions import IsStaffMember


class AgentSettingsView(APIView):
    permission_classes = [IsStaffMember, AgentWritePermission]
    serializer_class = AgentSettingsSerializer

    def get(self, request):
        return Response(AgentSettingsSerializer(get_agent_settings()).data)

    def patch(self, request):
        settings_obj = get_agent_settings()
        serializer = AgentSettingsSerializer(settings_obj, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class AgentRunView(APIView):
    permission_classes = [IsStaffMember, AgentWritePermission]

    @extend_schema(request=OpenApiTypes.OBJECT, responses={202: AgentRunSerializer})
    def post(self, request):
        sources = request.data.get("sources") or None
        max_items = request.data.get("max_items") or None
        media_types = request.data.get("media_types") or None
        if media_types is not None:
            if not isinstance(media_types, list) or any(
                t not in ("movie", "series") for t in media_types
            ):
                return Response(
                    {"media_types": "باید فهرستی شامل movie و/یا series باشد."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        if max_items is not None:
            try:
                max_items = max(1, min(int(max_items), 1000))
            except (TypeError, ValueError):
                return Response({"max_items": "باید عدد باشد."}, status=status.HTTP_400_BAD_REQUEST)

        recent_running = AgentRun.objects.filter(
            status=AgentRun.STATUS_RUNNING,
            started_at__gte=timezone.now() - timedelta(minutes=30),
        ).exists()
        if recent_running:
            return Response(
                {"detail": "یک اجرای ایجنت همین حالا در حال انجام است؛ صبر کنید تمام شود."},
                status=status.HTTP_409_CONFLICT,
            )
        agent = ContentAgent()
        run = agent.run_async(
            triggered_by=request.user,
            sources=sources,
            max_items=max_items,
            media_types=media_types,
        )
        return Response(AgentRunSerializer(run).data, status=status.HTTP_202_ACCEPTED)


class AgentImportByImdbView(APIView):
    permission_classes = [IsStaffMember, AgentWritePermission]

    @extend_schema(request=OpenApiTypes.OBJECT, responses={200: OpenApiTypes.OBJECT, 201: OpenApiTypes.OBJECT})
    def post(self, request):
        imdb_id = request.data.get("imdb_id") or ""
        media_type = request.data.get("media_type") or None
        if media_type is not None and media_type not in ("movie", "series"):
            return Response(
                {"media_type": "باید movie یا series باشد (یا خالی برای تشخیص خودکار)."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        agent = ContentAgent()
        try:
            item = agent.import_by_imdb(imdb_id, media_type=media_type, triggered_by=request.user)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except ImdbNotFound as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except AmbiguousImdb as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        except AlreadyExists:
            existing = self._find_existing(imdb_id)
            media, media_type = self._find_existing_media(imdb_id)
            if media is None:
                return Response(
                    {"detail": "این اثر قبلاً در سایت هست.", "existing": existing},
                    status=status.HTTP_409_CONFLICT,
                )
            item = (
                AgentImportedItem.objects.filter(media_type=media_type, object_id=media.id)
                .order_by("-id")
                .first()
            )
            summary = None
            try:
                summary = ContentAgent().fetch_downloads_for(media, media_type)
            except Exception:
                summary = None
            return Response(
                {
                    "detail": "این اثر قبلاً در سایت بود؛ گرفتن لینک دانلودش دوباره تلاش شد.",
                    "already_exists": True,
                    "existing": existing,
                    "item": AgentImportedItemSerializer(item).data if item else None,
                    "summary": summary,
                },
                status=status.HTTP_200_OK,
            )
        return Response(
            {
                "item": AgentImportedItemSerializer(item).data,
                "summary": getattr(item, "download_summary", None),
            },
            status=status.HTTP_201_CREATED,
        )

    @staticmethod
    def _find_existing_media(imdb_id):
        try:
            normalized = normalize_imdb_id(imdb_id)
        except ValueError:
            return None, None
        for model, media_type in ((Movie, "movie"), (Series, "series")):
            media = model.objects.filter(imdb_id=normalized).first()
            if media is not None:
                return media, media_type
        return None, None

    @staticmethod
    def _find_existing(imdb_id):
        media, media_type = AgentImportByImdbView._find_existing_media(imdb_id)
        if media is None:
            return None
        base = "movies" if media_type == "movie" else "series"
        return {
            "media_type": media_type,
            "id": media.id,
            "title": media.title,
            "admin_edit_path": f"/admin/{base}/{media.id}/edit",
        }


class AgentRunListView(APIView):
    permission_classes = [IsStaffMember]

    @extend_schema(responses={200: AgentRunSerializer(many=True)})
    def get(self, request):
        runs = get_recent_runs()
        return Response(AgentRunSerializer(runs, many=True).data)


class AgentDraftListView(APIView):
    permission_classes = [IsStaffMember]

    @extend_schema(
        parameters=[
            OpenApiParameter("status", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
            OpenApiParameter("media_type", OpenApiTypes.STR, OpenApiParameter.QUERY, required=False),
        ],
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        qs = get_drafts_queryset(
            status_param=request.query_params.get("status", "pending"),
            media_type=request.query_params.get("media_type"),
        )
        items = attach_draft_metrics(qs[:200])
        return Response(
            {
                "results": AgentImportedItemSerializer(items, many=True).data,
                "counts": get_draft_status_counts(),
            }
        )


def _set_media_active(item, active):
    model = Movie if item.media_type == "movie" else Series
    if item.object_id:
        model.objects.filter(id=item.object_id).update(is_active=active)


def _get_media(item):
    model = Movie if item.media_type == "movie" else Series
    if not item.object_id:
        return None
    return model.objects.filter(id=item.object_id).first()


class AgentDraftFetchDownloadsView(APIView):
    permission_classes = [IsStaffMember, AgentWritePermission]

    @extend_schema(request=None, responses={200: OpenApiTypes.OBJECT})
    def post(self, request, pk):
        try:
            item = AgentImportedItem.objects.get(pk=pk)
        except AgentImportedItem.DoesNotExist:
            return Response({"detail": "یافت نشد."}, status=status.HTTP_404_NOT_FOUND)
        media = _get_media(item)
        if media is None:
            return Response(
                {"detail": "اثر این پیش‌نویس در سایت پیدا نشد."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        summary = ContentAgent().fetch_downloads_for(media, item.media_type)
        return Response(
            {
                "summary": summary,
                "item": AgentImportedItemSerializer(item).data,
            }
        )


class AgentDraftActionView(APIView):
    permission_classes = [IsStaffMember, AgentWritePermission]

    @extend_schema(request=None, responses={200: AgentImportedItemSerializer})
    def post(self, request, pk, action):
        if action not in ("approve", "reject"):
            return Response({"detail": "عملیات نامعتبر است."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            item = AgentImportedItem.objects.get(pk=pk)
        except AgentImportedItem.DoesNotExist:
            return Response({"detail": "یافت نشد."}, status=status.HTTP_404_NOT_FOUND)
        return Response(self._apply(request, item, action))

    def _apply(self, request, item, action):
        if action == "approve":
            if _get_media(item) is None:
                raise ValidationError("اثر این پیش‌نویس در سایت پیدا نشد (احتمالاً حذف شده است).")
            _set_media_active(item, True)
            item.status = AgentImportedItem.STATUS_APPROVED
        else:
            _set_media_active(item, False)
            item.status = AgentImportedItem.STATUS_REJECTED
        item.reviewed_by = request.user
        item.reviewed_at = timezone.now()
        item.save(update_fields=["status", "reviewed_by", "reviewed_at"])
        return AgentImportedItemSerializer(item).data


class AgentDraftBulkActionView(APIView):
    permission_classes = [IsStaffMember, AgentWritePermission]

    @extend_schema(request=OpenApiTypes.OBJECT, responses={200: OpenApiTypes.OBJECT})
    def post(self, request):
        ids = request.data.get("ids") or []
        action = request.data.get("action")
        if action not in ("approve", "reject") or not isinstance(ids, list):
            return Response(
                {"detail": "ids و action (approve/reject) لازم است."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        action_view = AgentDraftActionView()
        updated = 0
        for item in AgentImportedItem.objects.filter(id__in=ids):
            action_view._apply(request, item, action)
            updated += 1
        return Response({"updated": updated})
