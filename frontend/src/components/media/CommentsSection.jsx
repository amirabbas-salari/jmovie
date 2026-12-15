import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import { FiThumbsUp, FiThumbsDown, FiChevronRight, FiChevronLeft, FiSend } from "react-icons/fi";
import { useAuth } from "@/hooks/useAuth";

function CommentCard({ comment }) {
  const username =
    typeof comment.user === "string"
      ? comment.user
      : comment.user?.name || comment.user?.username || "کاربر";

  const avatar = typeof comment.user === "object" ? comment.user?.avatar : null;

  const initial = username?.trim()?.[0]?.toUpperCase() || "؟";
  const likes = comment.likes ?? 0;
  const dislikes = comment.dislikes ?? 0;

  return (
    <div className="flex w-[240px] flex-shrink-0 flex-col rounded-xl border border-white/5 bg-rose-950 p-4 shadow-lg">
      {/* هدر: آواتار + نام */}
      <div className="flex items-center gap-3">
        {avatar ? (
          <img
            src={avatar || "/avatar.webp"}
            alt={username}
            className="h-9 w-9 flex-shrink-0 rounded-full object-cover"
            onError={(e) => {
              e.target.src = "/avatar.webp";
            }}
          />
        ) : (
          <span className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-rose-500 to-[#9333ea] text-sm font-bold text-white">
            {initial}
          </span>
        )}
        <span className="truncate text-sm font-medium text-rose-200">{username}</span>
      </div>

      {/* متن کامنت */}
      <p className="mt-4 text-sm leading-6 text-rose-300">{comment.text}</p>

      {/* شمارنده‌ها */}
      <div className="mt-4 flex items-center justify-start gap-4 text-xs text-gray-300">
        <span className="flex items-center gap-1">
          <FiThumbsDown className="h-3.5 w-3.5" />
          {dislikes}
        </span>
        <span className="flex items-center gap-1">
          <FiThumbsUp className="h-3.5 w-3.5" />
          {likes > 0 ? `+${likes}` : likes}
        </span>
      </div>
    </div>
  );
}

export default function CommentsSection({ comments = [], onAddComment }) {
  const { user } = useAuth();
  const scrollRef = useRef(null);
  const [text, setText] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [feedback, setFeedback] = useState({ type: "", message: "" });

  const scroll = (dir) => {
    const el = scrollRef.current;
    if (!el) return;

    const amount = el.clientWidth * 0.8;

    el.scrollBy({
      left: dir === "next" ? -amount : amount,
      behavior: "smooth",
    });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!onAddComment || !text.trim() || submitting) return;
    setSubmitting(true);
    setFeedback({ type: "", message: "" });
    try {
      await onAddComment(text.trim());
      setText("");
      setFeedback({
        type: "success",
        message: "نظر شما ثبت شد و پس از تأیید مدیر نمایش داده می‌شود.",
      });
    } catch (err) {
      const msg =
        err?.response?.data?.detail ||
        err?.response?.data?.text?.[0] ||
        "خطا در ثبت نظر؛ دوباره تلاش کنید.";
      setFeedback({ type: "error", message: msg });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section dir="rtl" className="px-5 py-10 sm:px-14 lg:px-20">
      {/* سرتیتر */}
      <div className="mb-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <span className="h-6 w-1 rounded-full bg-gradient-to-b from-rose-500 to-[#9333ea] shadow-[0_0_10px_[#9333ea]]" />
          <h2 className="text-xl font-bold tracking-tight sm:text-2xl">نظرات</h2>
          {comments.length > 0 && (
            <span className="rounded-full bg-white/10 px-2.5 py-0.5 text-xs text-white/70">
              {comments.length}
            </span>
          )}
        </div>
      </div>

      {/* فرم ثبت نظر */}
      {onAddComment && (
        <div className="mb-8 rounded-2xl border border-white/10 bg-white/[0.03] p-4 backdrop-blur-sm">
          {user ? (
            <form onSubmit={handleSubmit} className="space-y-3">
              <textarea
                value={text}
                onChange={(e) => setText(e.target.value)}
                rows={3}
                maxLength={2000}
                placeholder="نظر خود را درباره این اثر بنویسید..."
                className="w-full resize-none rounded-xl border border-white/10 bg-black/30 p-3 text-sm text-white placeholder:text-white/40 outline-none focus:border-rose-500/60"
              />
              <div className="flex flex-wrap items-center justify-between gap-3">
                {feedback.message ? (
                  <p
                    className={`text-xs ${
                      feedback.type === "error" ? "text-red-400" : "text-emerald-400"
                    }`}
                  >
                    {feedback.message}
                  </p>
                ) : (
                  <span className="text-xs text-white/40">نظرات پس از تأیید منتشر می‌شوند.</span>
                )}
                <button
                  type="submit"
                  disabled={submitting || !text.trim()}
                  className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-rose-600 to-purple-600 px-5 py-2 text-xs font-bold text-white transition hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  <FiSend className="h-3.5 w-3.5" />
                  {submitting ? "در حال ارسال..." : "ثبت نظر"}
                </button>
              </div>
            </form>
          ) : (
            <div className="flex flex-wrap items-center justify-between gap-3 text-sm text-white/70">
              <span>برای ثبت نظر باید وارد حساب کاربری خود شوید.</span>
              <Link
                to="/login"
                className="rounded-xl bg-white/10 px-4 py-2 text-xs font-semibold text-white transition hover:bg-white/20"
              >
                ورود به حساب
              </Link>
            </div>
          )}
        </div>
      )}

      {/* لیست کارت‌ها */}
      {comments.length > 0 ? (
        <div className="group/row relative">
          <div
            ref={scrollRef}
            className="flex gap-5 overflow-x-auto scroll-smooth pb-3 pr-16 pl-2 [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none]"
          >
            {/* دکمه قبلی */}
            <button
              type="button"
              onClick={() => scroll("prev")}
              aria-label="قبلی"
              className="absolute right-0 top-1/2 z-20 hidden h-full w-16 -translate-y-1/2 items-center justify-center bg-gradient-to-l from-black/80 to-transparent opacity-0 transition-opacity duration-300 group-hover/row:opacity-100 md:flex"
            >
              <span className="grid h-11 w-11 place-items-center rounded-full bg-white/10 backdrop-blur-md transition-all hover:scale-110 hover:bg-white/20">
                <FiChevronRight className="text-2xl text-white" />
              </span>
            </button>

            {/* دکمه بعدی */}
            <button
              type="button"
              onClick={() => scroll("next")}
              aria-label="بعدی"
              className="absolute left-0 top-1/2 z-20 hidden h-full w-16 -translate-y-1/2 items-center justify-center bg-gradient-to-r from-black/80 to-transparent opacity-0 transition-opacity duration-300 group-hover/row:opacity-100 md:flex"
            >
              <span className="grid h-11 w-11 place-items-center rounded-full bg-white/10 backdrop-blur-md transition-all hover:scale-110 hover:bg-white/20">
                <FiChevronLeft className="text-2xl text-white" />
              </span>
            </button>

            {comments.map((c) => (
              <CommentCard key={c.id} comment={c} />
            ))}
          </div>
        </div>
      ) : (
        <p className="text-sm text-gray-500">هنوز نظری ثبت نشده است.</p>
      )}
    </section>
  );
}
