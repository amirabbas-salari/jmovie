from django.urls import path

from apps.search.api.v1.views import GlobalSearchView, MovieSearchView, SeriesSearchView

urlpatterns = [
    path("", GlobalSearchView.as_view(), name="global-search"),
    path("movies/", MovieSearchView.as_view(), name="movie-search"),
    path("series/", SeriesSearchView.as_view(), name="series-search"),
]
