from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import generics, permissions, status, viewsets
from rest_framework.exceptions import AuthenticationFailed as JwtAuthenticationFailed
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle, ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.accounts.api.v1.permissions import IsListItemOwner, IsOwner
from apps.accounts.api.v1.serializers import (
    EpisodeWatchStatusSerializer,
    LogoutSerializer,
    MovieUserStatusSerializer,
    SeriesUserStatusSerializer,
    UserListItemSerializer,
    UserListSerializer,
    UserRegisterSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from apps.accounts.models import (
    EpisodeWatchStatus,
    MovieUserStatus,
    SeriesUserStatus,
    UserList,
    UserListItem,
)
from apps.accounts.selectors import get_my_list_ids, get_my_lists_data
from apps.accounts.services import blacklist_refresh_token, toggle_my_list_item
from apps.movies.api.v1.serializers import MovieListSerializer
from apps.series.api.v1.serializers import SeriesListSerializer


class PersianTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        try:
            return super().validate(attrs)
        except JwtAuthenticationFailed:
            raise JwtAuthenticationFailed("نام کاربری یا رمز عبور اشتباه است.")


class ThrottledTokenObtainPairView(TokenObtainPairView):
    serializer_class = PersianTokenObtainPairSerializer
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"


@extend_schema(tags=["Accounts - Auth"], summary="User logout (blacklist refresh token)")
class LogoutView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        blacklist_refresh_token(serializer.validated_data["refresh"])
        return Response({"detail": "خروج با موفقیت انجام شد."}, status=status.HTTP_200_OK)


@extend_schema(tags=["Accounts - Auth"], summary="User registration")
class UserRegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [AnonRateThrottle, ScopedRateThrottle]
    throttle_scope = "register"

    @extend_schema(
        summary="ثبت‌نام کاربر جدید",
        request=UserRegisterSerializer,
        responses={
            201: UserSerializer,
            400: OpenApiResponse(description="اطلاعات واردشده ناقص یا تکراری."),
        },
        tags=["User"],
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)


@extend_schema_view(
    retrieve=extend_schema(tags=["Accounts - Profile"], summary="Get current user profile"),
    update=extend_schema(tags=["Accounts - Profile"], summary="Update user profile"),
    partial_update=extend_schema(tags=["Accounts - Profile"], summary="Partially update user profile"),
)
class UserProfileView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "profile_update"

    def get_serializer_class(self):
        if self.request.method in ["PUT", "PATCH"]:
            return UserUpdateSerializer
        return UserSerializer

    def get_object(self):
        return self.request.user


@extend_schema_view(
    list=extend_schema(tags=["Accounts - Lists"], summary="List user lists"),
    create=extend_schema(tags=["Accounts - Lists"], summary="Create new user list"),
)
class UserListViewSet(viewsets.ModelViewSet):
    queryset = UserList.objects.none()
    serializer_class = UserListSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UserList.objects.none()
        return UserList.objects.filter(user=self.request.user).prefetch_related("items")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


@extend_schema_view(
    list=extend_schema(tags=["Accounts - Lists"], summary="List items in a user list"),
    create=extend_schema(tags=["Accounts - Lists"], summary="Add item to user list"),
    destroy=extend_schema(tags=["Accounts - Lists"], summary="Remove item from user list"),
)
class UserListItemViewSet(viewsets.ModelViewSet):
    queryset = UserListItem.objects.none()
    serializer_class = UserListItemSerializer
    permission_classes = [permissions.IsAuthenticated, IsListItemOwner]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return UserListItem.objects.none()
        qs = UserListItem.objects.filter(user_list__user=self.request.user).select_related(
            "user_list", "content_type"
        )
        list_pk = self.kwargs.get("list_pk")
        if list_pk is not None:
            qs = qs.filter(user_list_id=list_pk)
        return qs

    def get_serializer(self, *args, **kwargs):
        list_pk = self.kwargs.get("list_pk")
        if list_pk is not None and "data" in kwargs:
            data = kwargs["data"].copy()
            data["user_list"] = list_pk
            kwargs["data"] = data
        return super().get_serializer(*args, **kwargs)

    def _get_owned_user_list(self, serializer):
        list_pk = self.kwargs.get("list_pk")
        if list_pk is not None:
            try:
                return UserList.objects.get(pk=list_pk, user=self.request.user)
            except UserList.DoesNotExist:
                raise PermissionDenied("این لیست متعلق به شما نیست یا وجود ندارد.")

        user_list = serializer.validated_data.get("user_list")
        if user_list is None:
            raise ValidationError({"user_list": "شناسه‌ی لیست (user_list) الزامی است."})
        if user_list.user_id != self.request.user.id:
            raise PermissionDenied("این لیست متعلق به شما نیست یا وجود ندارد.")
        return user_list

    def perform_create(self, serializer):
        user_list = self._get_owned_user_list(serializer)
        serializer.save(user_list=user_list)


class MyListsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Accounts - Lists"],
        summary="Get user's standard lists (favorites, watchlist, watched)",
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        raw_lists = get_my_lists_data(request.user)
        context = {"request": request}
        payload = {}
        for list_name, entries in raw_lists.items():
            serialized_entries = []
            for entry in entries:
                media = entry["media"]
                if entry["media_type"] == "movie":
                    media_data = MovieListSerializer(media, context=context).data
                else:
                    media_data = SeriesListSerializer(media, context=context).data
                serialized_entries.append(
                    {
                        "media_type": entry["media_type"],
                        "added_at": entry["added_at"],
                        "media": media_data,
                    }
                )
            payload[list_name] = serialized_entries
        return Response(payload)


class MyListIdsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Accounts - Lists"],
        summary="Get media IDs in user's standard lists",
        responses={200: OpenApiTypes.OBJECT},
    )
    def get(self, request):
        return Response(get_my_list_ids(request.user))


class MyListToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        tags=["Accounts - Lists"],
        summary="Toggle media item in a user's standard list",
        request=OpenApiTypes.OBJECT,
        responses={200: OpenApiTypes.OBJECT},
    )
    def post(self, request):
        payload = toggle_my_list_item(
            user=request.user,
            media_type=request.data.get("media_type"),
            list_name=request.data.get("list"),
            media_id=request.data.get("media_id"),
        )
        return Response(payload, status=status.HTTP_200_OK)


class MovieUserStatusViewSet(viewsets.ModelViewSet):
    queryset = MovieUserStatus.objects.none()
    serializer_class = MovieUserStatusSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return MovieUserStatus.objects.none()
        return MovieUserStatus.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class SeriesUserStatusViewSet(viewsets.ModelViewSet):
    queryset = SeriesUserStatus.objects.none()
    serializer_class = SeriesUserStatusSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return SeriesUserStatus.objects.none()
        return SeriesUserStatus.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class EpisodeWatchStatusViewSet(viewsets.ModelViewSet):
    queryset = EpisodeWatchStatus.objects.none()
    serializer_class = EpisodeWatchStatusSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwner]

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):
            return EpisodeWatchStatus.objects.none()
        return EpisodeWatchStatus.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
