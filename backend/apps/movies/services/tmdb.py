import requests
from django.conf import settings

BASE_URL = "https://api.themoviedb.org/3"


class TMDBClient:
    def __init__(self):
        self.api_key = settings.TMDB_API_KEY
        self.timeout = 30
        self.session = requests.Session()

    def _get(self, endpoint, params=None):
        response = self.session.get(
            f"{BASE_URL}/{endpoint}",
            params={
                "api_key": self.api_key,
                **(params or {}),
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()

    def find_movie(self, imdb_id):
        data = self._get(f"find/{imdb_id}", {"external_source": "imdb_id"})
        results = data.get("movie_results") or []
        return results[0]["id"] if results else None

    def find_tv(self, imdb_id):
        data = self._get(f"find/{imdb_id}", {"external_source": "imdb_id"})
        results = data.get("tv_results") or []
        return results[0]["id"] if results else None

    def person_details(self, tmdb_id, language="en-US"):
        return self._get(f"person/{tmdb_id}", {"language": language})

    def movie_details(self, tmdb_id, language="en-US"):
        return self._get(f"movie/{tmdb_id}", {"language": language})

    def tv_details(self, tmdb_id, language="en-US"):
        return self._get(f"tv/{tmdb_id}", {"language": language})

    def get_genres(self, language="en-US"):
        return self._get("genre/movie/list", {"language": language})["genres"]

    def movie_images(self, tmdb_id):
        return self._get(f"movie/{tmdb_id}/images")

    def tv_images(self, tmdb_id):
        return self._get(f"tv/{tmdb_id}/images")

    def season_details(self, tv_id, season_number, language="en-US"):
        return self._get(f"tv/{tv_id}/season/{season_number}", {"language": language})

    def episode_details(self, tv_id, season_number, episode_number, language="fa-IR"):
        return self._get(
            f"tv/{tv_id}/season/{season_number}/episode/{episode_number}",
            {"language": language},
        )

    def movie_full_details(self, tmdb_id, language="fa-IR"):
        return self._get(
            f"movie/{tmdb_id}",
            {
                "language": language,
                "append_to_response": "credits,external_ids,images",
                "include_image_language": "en,null",
            },
        )

    def tv_full_details(self, tmdb_id, language="fa-IR"):
        return self._get(
            f"tv/{tmdb_id}",
            {
                "language": language,
                "append_to_response": "credits,external_ids,images",
                "include_image_language": "en,null",
            },
        )
