import { getSeries, listSeries } from "../../services/catalogService";
import { createComment, listComments } from "../../services/commentsService";
import { useAuth } from "@/hooks/useAuth";
import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";

import DetailsHero from "../../components/details/DetailsHero";
import AboutSection from "../../components/details/AboutSection";
import CastSection from "../../components/media/CastRow";
// import SeasonsSection from "../../components/series-details/--SeasonsSection";
import Gallery from "../../components/details/Gallery";
import MediaRow from "../../components/media/MediaRow";
import CommentsSection from "../../components/media/CommentsSection";
import SeasonsSection from "../../components/series-details/index";
import { normalize } from "../../utils/movie";
import { useSeo } from "../../seo/useSeo";
import { breadcrumbJsonLd, seriesJsonLd } from "../../seo/jsonLd";

const SeriesDetails = () => {
  const navigate = useNavigate();
  const { slug } = useParams();
  const { user } = useAuth();
  const [seriesState, setSeriesState] = useState({
    slug: null,
    series: null,
    suggestions: [],
    comments: [],
  });

  const series = seriesState.slug === slug ? seriesState.series : null;
  const suggestions = seriesState.slug === slug ? seriesState.suggestions : [];
  const comments = seriesState.slug === slug ? seriesState.comments : [];
  const loading = seriesState.slug !== slug;

  // سئو: تایتل/دیسکریپشن هدفمند برای «دانلود سریال X» + داده‌ی ساخت‌یافته
  useSeo({
    title: series
      ? `دانلود سریال ${series.title} (${series.original_title || ""} ${series.year || ""}) با زیرنویس فارسی | مووی‌ورس`
      : "دانلود سریال | مووی‌ورس",
    description: series
      ? `دانلود و تماشای آنلاین سریال ${series.title} (${series.original_title || ""}) با امتیاز ${series.imdb_rating || "—"} در IMDb، زیرنویس فارسی و کیفیت‌های متنوع در مووی‌ورس. ${series.description ? String(series.description).slice(0, 110) : ""}`
      : undefined,
    keywords: series
      ? `دانلود سریال ${series.original_title}, دانلود سریال ${series.title}, ${series.original_title} با زیرنویس فارسی, تماشای آنلاین ${series.original_title}`
      : undefined,
    path: series ? `/series/${series.slug}` : undefined,
    image: series?.backdrop_url || series?.poster_url,
    type: "video.tv_show",
    jsonLd: series
      ? [
          seriesJsonLd(series),
          breadcrumbJsonLd([
            { name: "خانه", path: "/" },
            { name: "سریال‌ها", path: "/series" },
            { name: series.title, path: `/series/${series.slug}` },
          ]),
        ]
      : undefined,
  });

  // ارسال کامنت جدید
  const handleAddComment = async (text) => {
    if (!text?.trim() || !series?.id) return;
    const created = await createComment({
      contentType: "series",
      objectId: series.id,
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
    setSeriesState((prev) => ({
      ...prev,
      comments: [newComment, ...prev.comments],
    }));
  };

  useEffect(() => {
    let alive = true;

    getSeries(slug)
      .then(async (raw) => {
        if (!alive) return;
        const data = normalize(raw);
        setSeriesState({
          slug,
          series: data,
          suggestions: [],
          comments: [],
        });

        const g = data.genres?.[0]?.slug;
        const [commentsRes, suggestionsRes] = await Promise.allSettled([
          listComments({
            contentType: "series",
            objectId: data.id,
          }),
          g ? listSeries({ genre: g, page_size: 8 }) : Promise.resolve(null),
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
        const suggestionsList = rawSuggestions.filter((s) => s.slug !== slug);

        setSeriesState((prev) =>
          prev.slug === slug
            ? { ...prev, comments: commentsList, suggestions: suggestionsList }
            : prev
        );
      })
      .catch(() => {
        if (alive) {
          setSeriesState({
            slug,
            series: null,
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

  if (!series) return null;

  return (
    <main className="bg-[#08040d]">
      <DetailsHero media={series} mediaType="series" />
      <Gallery images={series.gallery} title={series.title} />

      <AboutSection title={series.title} description={series.description} />

      <div className="mx-auto flex max-w-7xl flex-col gap-14 px-[3%] py-14">
        <SeasonsSection seasons={series.seasons} />
      </div>

      <div className="mx-auto max-w-7xl">
        <CastSection cast={series.cast} title={"عوامل"} />
      </div>

      <div className="px-0">
        <MediaRow
          title="پیشنهادی"
          media={suggestions}
          type="series"
          onSeeAll={() => navigate("/series")}
        />

        <CommentsSection comments={comments} mediaId={series.id} onAddComment={handleAddComment} />
      </div>
    </main>
  );
};

export default SeriesDetails;
