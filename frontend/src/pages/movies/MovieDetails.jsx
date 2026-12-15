import { getMovie, listMovies } from "../../services/catalogService";
import { createComment, listComments } from "../../services/commentsService";
import { useAuth } from "@/hooks/useAuth";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import DetailsHero from "../../components/details/DetailsHero";
import AboutSection from "../../components/details/AboutSection";
import CastSection from "../../components/media/CastRow";
// import DownloadSection from "../../components/details/DownloadSection";
import DownloadSection from "../../components/downloads/DownloadSection";
import Gallery from "../../components/details/Gallery";
import MediaRow from "../../components/media/MediaRow";
import CommentsSection from "../../components/media/CommentsSection";
import { normalize } from "../../utils/movie";
import { useSeo } from "../../seo/useSeo";
import { breadcrumbJsonLd, movieJsonLd } from "../../seo/jsonLd";

const MovieDetails = () => {
  const navigate = useNavigate();
  const { slug } = useParams();
  const { user } = useAuth();
  const [movieState, setMovieState] = useState({
    slug: null,
    movie: null,
    suggestions: [],
    comments: [],
  });

  const movie = movieState.slug === slug ? movieState.movie : null;
  const suggestions = movieState.slug === slug ? movieState.suggestions : [];
  const comments = movieState.slug === slug ? movieState.comments : [];
  const loading = movieState.slug !== slug;

  // سئو: تایتل/دیسکریپشن هدفمند برای «دانلود فیلم X» + داده‌ی ساخت‌یافته
  useSeo({
    title: movie
      ? `دانلود فیلم ${movie.title} (${movie.original_title || ""} ${movie.year || ""}) با زیرنویس فارسی | مووی‌ورس`
      : "دانلود فیلم | مووی‌ورس",
    description: movie
      ? `دانلود و تماشای آنلاین فیلم ${movie.title} (${movie.original_title || ""}) محصول ${movie.year || ""} با امتیاز ${movie.imdb_rating || "—"} در IMDb، زیرنویس فارسی و کیفیت‌های 480p تا 4K در مووی‌ورس. ${movie.description ? String(movie.description).slice(0, 110) : ""}`
      : undefined,
    keywords: movie
      ? `دانلود فیلم ${movie.original_title}, دانلود فیلم ${movie.title}, ${movie.original_title} با زیرنویس فارسی, تماشای آنلاین ${movie.original_title}`
      : undefined,
    path: movie ? `/movie/${movie.slug}` : undefined,
    image: movie?.backdrop_url || movie?.poster_url,
    type: "video.movie",
    jsonLd: movie
      ? [
          movieJsonLd(movie),
          breadcrumbJsonLd([
            { name: "خانه", path: "/" },
            { name: "فیلم‌ها", path: "/movies" },
            { name: movie.title, path: `/movie/${movie.slug}` },
          ]),
        ]
      : undefined,
  });

  // ارسال کامنت جدید
  const handleAddComment = async (text) => {
    if (!text?.trim() || !movie?.id) return;
    const created = await createComment({
      contentType: "movie",
      objectId: movie.id,
      text,
    });
    const newComment = {
      ...created,
      user: {
        id: user?.id,
        username: user?.username || "شما",
        avatar: user?.avatar || null,
      },
    };
    setMovieState((prev) => ({
      ...prev,
      comments: [newComment, ...prev.comments],
    }));
  };

  useEffect(() => {
    let alive = true;

    getMovie(slug)
      .then(async (raw) => {
        if (!alive) return;
        const data = normalize(raw);
        setMovieState({
          slug,
          movie: data,
          suggestions: [],
          comments: [],
        });

        const g = data.genres?.[0]?.slug;
        const [commentsRes, suggestionsRes] = await Promise.allSettled([
          listComments({
            contentType: "movie",
            objectId: data.id,
          }),
          g ? listMovies({ genre: g, page_size: 8 }) : Promise.resolve(null),
        ]);

        if (!alive) return;
        if (commentsRes.status === "rejected") {
          console.error("Comments failed", commentsRes.reason);
        }
        if (suggestionsRes.status === "rejected") {
          console.error("Suggestions failed", suggestionsRes.reason);
        }

        const commentsList = commentsRes.status === "fulfilled" ? commentsRes.value : [];
        const rawSuggestions =
          suggestionsRes.status === "fulfilled" && suggestionsRes.value
            ? (suggestionsRes.value.results ?? suggestionsRes.value ?? [])
            : [];
        const suggestionsList = rawSuggestions.filter((m) => m.slug !== slug);

        setMovieState((prev) =>
          prev.slug === slug
            ? { ...prev, comments: commentsList, suggestions: suggestionsList }
            : prev
        );
      })
      .catch(() => {
        if (alive) {
          setMovieState({
            slug,
            movie: null,
            suggestions: [],
            comments: [],
          });
        }
      });

    return () => {
      alive = false;
    };
  }, [slug]);

  if (loading)
    return (
      <div className="flex min-h-screen items-center justify-center bg-[#08040d]">
        <div className="h-10 w-10 animate-spin rounded-full border-4 border-white/10 border-t-rose-500" />
      </div>
    );

  if (!movie) return null;

  return (
    <main className="bg-[#08040d]">
      <DetailsHero media={movie} mediaType="movie" />
      <Gallery images={movie.gallery} title={movie.title} />

      <AboutSection title={movie.title} description={movie.description} />

      <div className="mx-auto flex max-w-7xl flex-col gap-14 px-[3%] py-14">
        <DownloadSection downloads={movie.downloads} />
      </div>

      <div className="mx-auto max-w-7xl">
        <CastSection cast={movie.cast} title={"عوامل"} />
      </div>

      <div className="px-0">
        <MediaRow
          title="پیشنهادی"
          media={suggestions}
          type="movie"
          onSeeAll={() => navigate("/movies")}
        />

        <CommentsSection comments={comments} mediaId={movie.id} onAddComment={handleAddComment} />
      </div>
    </main>
  );
};

export default MovieDetails;
