import { useEffect, useState } from "react";
import { Pencil, Trash2 } from "lucide-react";
import { downloadsApi, episodesApi, moviesApi, seriesApi, getApiError } from "../services/adminApi";
import { useAdmin } from "@/admin/hooks/useAdmin";
import { P } from "../permissions";
import {
  Badge,
  ConfirmModal,
  EmptyState,
  ErrorBox,
  Field,
  Modal,
  Pagination,
  PrimaryBtn,
  SearchBox,
  Spinner,
  GhostBtn,
} from "../components/ui";
import { inputCls, useAdminList, useDebounced } from "../components/adminUtils";
import { Loader2 } from "lucide-react";

const TYPE_LABELS = { movie: "فیلم", series: "سریال", episode: "قسمت" };
const emptyForm = {
  target_type: "movie",
  object_id: "",
  title: "",
  quality: "1080p",
  language: "زیرنویس چسبیده",
  subtitle: false,
  size: "",
  url: "",
  is_vip: false,
  is_active: true,
};

export default function Downloads() {
  const { can } = useAdmin();
  const [typeFilter, setTypeFilter] = useState("");
  const [vipFilter, setVipFilter] = useState("");
  const list = useAdminList(
    (params) =>
      downloadsApi.list({
        ...params,
        ...(typeFilter ? { target_type: typeFilter } : {}),
        ...(vipFilter ? { is_vip: vipFilter } : {}),
      }),
    [typeFilter, vipFilter]
  );
  const [form, setForm] = useState(null);
  const [saving, setSaving] = useState(false);
  const [toDelete, setToDelete] = useState(null);
  const [deleting, setDeleting] = useState(false);
  const [urlToolOpen, setUrlToolOpen] = useState(false);
  const [orphanCount, setOrphanCount] = useState(0);
  const [purgeConfirm, setPurgeConfirm] = useState(false);
  const [purging, setPurging] = useState(false);
  const [notice, setNotice] = useState("");
  const [pageError, setPageError] = useState("");

  const refreshOrphans = () => {
    downloadsApi
      .orphansCount()
      .then((d) => setOrphanCount(d.count))
      .catch(() => {});
  };
  useEffect(refreshOrphans, []);

  const purgeOrphans = async () => {
    setPurging(true);
    setPageError("");
    try {
      const res = await downloadsApi.purgeOrphans();
      setPurgeConfirm(false);
      setOrphanCount(0);
      setNotice(`${res.deleted} لینک یتیم (هدف حذف‌شده) پاک شد.`);
      list.reload();
    } catch (err) {
      setPageError(getApiError(err, "پاکسازی لینک‌های یتیم با خطا مواجه شد."));
      setPurgeConfirm(false);
    } finally {
      setPurging(false);
    }
  };

  const save = async () => {
    setSaving(true);
    try {
      const payload = {
        ...form,
        content_type: form.target_type,
        object_id: Number(form.object_id),
      };
      if (form.id) await downloadsApi.update(form.id, payload);
      else await downloadsApi.create(payload);
      setForm(null);
      list.reload();
    } finally {
      setSaving(false);
    }
  };

  const confirmDelete = async () => {
    setDeleting(true);
    try {
      await downloadsApi.remove(toDelete.id);
      list.setItems((p) => p.filter((d) => d.id !== toDelete.id));
      setToDelete(null);
      refreshOrphans();
    } finally {
      setDeleting(false);
    }
  };

  return (
    <div>
      <div className="mb-6 flex flex-wrap items-center gap-4">
        <div>
          <h1 className="text-xl font-bold text-zinc-50 sm:text-2xl">لینک‌های دانلود</h1>
          <p className="mt-1 text-sm text-zinc-500">
            همه‌ی لینک‌های فیلم، سریال و قسمت‌ها در یک جا
          </p>
        </div>
        <span className="ms-auto flex flex-wrap gap-2">
          {can(P.downloadDelete) && orphanCount > 0 && (
            <GhostBtn onClick={() => setPurgeConfirm(true)}>
              <Trash2 className="h-4 w-4" /> پاکسازی لینک‌های یتیم ({orphanCount})
            </GhostBtn>
          )}
          {can(P.downloadDelete) && (
            <GhostBtn onClick={() => setUrlToolOpen(true)}>
              <Trash2 className="h-4 w-4" /> حذف لینک با آدرس
            </GhostBtn>
          )}
          {can(P.downloadAdd) && (
            <PrimaryBtn onClick={() => setForm({ ...emptyForm })}>افزودن لینک</PrimaryBtn>
          )}
        </span>
      </div>

      <div className="mb-5 flex flex-wrap gap-3">
        <SearchBox
          value={list.search}
          onChange={list.setSearch}
          placeholder="جستجو در لینک‌ها (کیفیت، زبان، آدرس)..."
        />
        <select
          value={typeFilter}
          onChange={(e) => setTypeFilter(e.target.value)}
          className="w-36 rounded-xl border border-white/10 bg-white/5 px-3 py-2.5 text-sm outline-none focus:border-red-500/40"
        >
          <option value="">همه هدف‌ها</option>
          <option value="movie">فیلم‌ها</option>
          <option value="series">سریال‌ها</option>
          <option value="episode">قسمت‌ها</option>
        </select>
        <select
          value={vipFilter}
          onChange={(e) => setVipFilter(e.target.value)}
          className="w-36 rounded-xl border border-white/10 bg-white/5 px-3 py-2.5 text-sm outline-none focus:border-red-500/40"
        >
          <option value="">VIP و عادی</option>
          <option value="true">فقط VIP</option>
          <option value="false">فقط عادی</option>
        </select>
      </div>

      {notice && (
        <div className="mb-5 rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-300">
          {notice}
        </div>
      )}
      <ErrorBox message={pageError || list.error} />
      {list.loading ? (
        <Spinner />
      ) : list.items.length === 0 ? (
        <EmptyState text="لینکی یافت نشد." />
      ) : (
        <>
          <div className="overflow-hidden rounded-2xl border border-white/10">
            <table className="w-full text-sm">
              <thead className="bg-white/[0.04] text-xs text-zinc-400">
                <tr>
                  <th className="px-4 py-3 text-right font-medium">هدف</th>
                  <th className="px-4 py-3 text-right font-medium">کیفیت</th>
                  <th className="hidden px-4 py-3 text-right font-medium lg:table-cell">
                    زبان / حجم
                  </th>
                  <th className="hidden px-4 py-3 text-right font-medium md:table-cell">وضعیت</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody className="divide-y divide-white/5">
                {list.items.map((d) => (
                  <tr key={d.id} className="bg-white/[0.02] hover:bg-white/[0.04]">
                    <td className="max-w-[240px] px-4 py-3">
                      <span className="block truncate font-medium text-zinc-100">
                        {d.target_title}
                      </span>
                      <span className="text-[11px] text-zinc-500">
                        {TYPE_LABELS[d.target_type] || d.target_type}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <Badge tone="red">{d.quality}</Badge>
                    </td>
                    <td className="hidden px-4 py-3 text-zinc-400 lg:table-cell">
                      {d.language} {d.size && `• ${d.size}`}
                    </td>
                    <td className="hidden px-4 py-3 md:table-cell">
                      <span className="flex gap-1">
                        {d.is_vip && <Badge tone="amber">VIP</Badge>}
                        {d.subtitle && <Badge>زیرنویس</Badge>}
                        {!d.is_active && <Badge tone="red">غیرفعال</Badge>}
                      </span>
                    </td>
                    <td className="px-4 py-3">
                      <span className="flex justify-end gap-1.5">
                        {can(P.downloadChange) && (
                          <button
                            onClick={() =>
                              setForm({ ...emptyForm, ...d, target_type: d.target_type })
                            }
                            className="flex h-8 w-8 items-center justify-center rounded-lg border border-white/10 bg-white/5 text-zinc-300 hover:bg-white/10"
                            aria-label="ویرایش لینک"
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </button>
                        )}
                        {can(P.downloadDelete) && (
                          <button
                            onClick={() => setToDelete(d)}
                            className="flex h-8 w-8 items-center justify-center rounded-lg border border-red-500/20 bg-red-500/10 text-red-400 hover:bg-red-500/20"
                            aria-label="حذف لینک"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <Pagination
            page={list.page}
            total={list.total}
            pageSize={list.pageSize}
            onChange={list.setPage}
          />
        </>
      )}

      {form && (
        <Modal
          title={form.id ? "ویرایش لینک دانلود" : "افزودن لینک دانلود"}
          onClose={() => setForm(null)}
          wide
        >
          <DownloadForm
            form={form}
            setForm={setForm}
            onSave={save}
            saving={saving}
            onCancel={() => setForm(null)}
          />
        </Modal>
      )}
      {toDelete && (
        <ConfirmModal
          title="حذف لینک"
          message={`لینک «${toDelete.quality}» برای «${toDelete.target_title}» حذف شود؟`}
          loading={deleting}
          onCancel={() => setToDelete(null)}
          onConfirm={confirmDelete}
        />
      )}
      {urlToolOpen && (
        <DeleteByUrlModal
          onClose={() => setUrlToolOpen(false)}
          onDeleted={() => {
            list.reload();
            refreshOrphans();
          }}
        />
      )}
      {purgeConfirm && (
        <ConfirmModal
          title="پاکسازی لینک‌های یتیم"
          message={`${orphanCount} لینک دانلود که هدفشان (فیلم/سریال/قسمت) دیگر وجود ندارد حذف شود؟ این لینک‌ها روی سایت نمایش داده نمی‌شوند و حذفشان اثری روی آثار موجود ندارد.`}
          confirmLabel="پاکسازی"
          loading={purging}
          onCancel={() => setPurgeConfirm(false)}
          onConfirm={purgeOrphans}
        />
      )}
    </div>
  );
}

// ---------------------------------------------------------------------------
// حذف لینک با آدرس: آدرس کامل وارد می‌شود، ردیف‌های دارای همان آدرس
// پیش‌نمایش داده می‌شوند و بعد از تأیید همه با هم حذف می‌شوند.
// ---------------------------------------------------------------------------
function DeleteByUrlModal({ onClose, onDeleted }) {
  const [url, setUrl] = useState("");
  const [matches, setMatches] = useState(null); // null = هنوز جستجو نشده
  const [searching, setSearching] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [error, setError] = useState("");
  const [doneMsg, setDoneMsg] = useState("");

  const find = async () => {
    const target = url.trim();
    if (!target) return;
    setSearching(true);
    setError("");
    setDoneMsg("");
    try {
      const d = await downloadsApi.list({ url: target, page_size: 100 });
      setMatches(d.items);
    } catch (err) {
      setError(getApiError(err, "جستجوی لینک با خطا مواجه شد."));
      setMatches(null);
    } finally {
      setSearching(false);
    }
  };

  const doDelete = async () => {
    setDeleting(true);
    setError("");
    try {
      const res = await downloadsApi.deleteByUrl(url.trim());
      setConfirming(false);
      setMatches(null);
      setDoneMsg(`${res.deleted} لینک با این آدرس حذف شد.`);
      onDeleted?.();
    } catch (err) {
      setError(getApiError(err, "حذف لینک با خطا مواجه شد."));
      setConfirming(false);
    } finally {
      setDeleting(false);
    }
  };

  return (
    <>
      <Modal title="حذف لینک با آدرس" onClose={onClose} wide>
        <div className="space-y-4">
          <Field label="آدرس کامل لینک دانلود">
            <input
              value={url}
              dir="ltr"
              autoFocus
              onChange={(e) => {
                setUrl(e.target.value);
                setMatches(null);
                setDoneMsg("");
              }}
              onKeyDown={(e) => {
                if (e.key === "Enter") find();
              }}
              className={inputCls}
              placeholder="https://..."
            />
          </Field>
          <p className="-mt-2 text-[11px] leading-5 text-zinc-500">
            تطبیق دقیق است: فقط ردیف‌هایی حذف می‌شوند که دقیقاً همین آدرس را دارند؛ اگر یک آدرس روی
            چند فیلم/قسمت ثبت شده باشد، همه نمایش داده می‌شوند.
          </p>
          {error && <ErrorBox message={error} />}
          {doneMsg && (
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-500/10 px-4 py-3 text-sm text-emerald-300">
              {doneMsg}
            </div>
          )}
          {matches !== null &&
            !doneMsg &&
            (matches.length === 0 ? (
              <p className="text-sm text-zinc-400">لینکی با این آدرس پیدا نشد.</p>
            ) : (
              <div className="space-y-3">
                <p className="text-sm text-zinc-300">{matches.length} ردیف با این آدرس پیدا شد:</p>
                <ul className="max-h-64 space-y-2 overflow-y-auto">
                  {matches.map((d) => (
                    <li
                      key={d.id}
                      className="flex flex-wrap items-center gap-2 rounded-xl border border-white/10 bg-white/[0.02] px-3.5 py-2.5"
                    >
                      <Badge tone="red">{d.quality}</Badge>
                      <span className="text-sm text-zinc-200">{d.target_title}</span>
                      <span className="text-[11px] text-zinc-500">
                        {TYPE_LABELS[d.target_type] || d.target_type}
                      </span>
                      {d.is_vip && <Badge tone="amber">VIP</Badge>}
                      <span className="w-full truncate text-[11px] text-zinc-500" dir="ltr">
                        {d.url}
                      </span>
                    </li>
                  ))}
                </ul>
                <button
                  type="button"
                  onClick={() => setConfirming(true)}
                  disabled={deleting}
                  className="inline-flex items-center gap-2 rounded-xl bg-red-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-red-500 disabled:opacity-50"
                >
                  <Trash2 className="h-4 w-4" /> حذف همه‌ی این {matches.length} لینک
                </button>
              </div>
            ))}
          <div className="flex gap-2 pt-1">
            <PrimaryBtn onClick={find} disabled={searching || !url.trim()}>
              {searching && <Loader2 className="h-4 w-4 animate-spin" />} یافتن لینک
            </PrimaryBtn>
            <GhostBtn onClick={onClose}>بستن</GhostBtn>
          </div>
        </div>
      </Modal>
      {confirming && (
        <ConfirmModal
          title="حذف لینک‌ها با این آدرس"
          message={`هر ${matches?.length ?? 0} ردیفی که دقیقاً این آدرس را دارد حذف شود؟ این کار قابل بازگشت نیست.`}
          loading={deleting}
          onCancel={() => setConfirming(false)}
          onConfirm={doDelete}
        />
      )}
    </>
  );
}

function DownloadForm({ form, setForm, onSave, saving, onCancel }) {
  const [targetQuery, setTargetQuery] = useState("");
  const [targets, setTargets] = useState([]);
  const debounced = useDebounced(targetQuery, 350);
  const set = (k) => (e) =>
    setForm((f) => ({
      ...f,
      [k]: e.target.type === "checkbox" ? e.target.checked : e.target.value,
    }));

  useEffect(() => {
    if (!debounced.trim()) return undefined;
    let alive = true;
    const api = { movie: moviesApi, series: seriesApi, episode: episodesApi }[form.target_type];
    api
      .list({ search: debounced, page_size: 8 })
      .then((d) => {
        if (alive) setTargets(d.items);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, [debounced, form.target_type]);

  const visibleTargets = debounced.trim() ? targets : [];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-2 gap-4">
        <Field label="نوع هدف">
          <select
            value={form.target_type}
            onChange={(e) => {
              setForm((f) => ({ ...f, target_type: e.target.value, object_id: "" }));
              setTargets([]);
            }}
            className={inputCls}
          >
            <option value="movie">فیلم</option>
            <option value="series">سریال</option>
            <option value="episode">قسمت</option>
          </select>
        </Field>
        <Field label="جستجوی هدف">
          <input
            value={targetQuery}
            onChange={(e) => {
              setTargetQuery(e.target.value);
              if (!e.target.value.trim()) setTargets([]);
            }}
            placeholder="نام فیلم/سریال/قسمت..."
            className={inputCls}
          />
        </Field>
      </div>
      {visibleTargets.length > 0 && (
        <ul className="divide-y divide-white/5 overflow-hidden rounded-xl border border-white/10">
          {visibleTargets.map((t) => (
            <li key={t.id}>
              <button
                type="button"
                onClick={() => {
                  setForm((f) => ({ ...f, object_id: t.id }));
                  setTargetQuery(t.title || `قسمت ${t.episode_number}`);
                }}
                className={`flex w-full items-center gap-2 px-3.5 py-2.5 text-right text-sm transition ${Number(form.object_id) === t.id ? "bg-red-600/15 text-red-200" : "text-zinc-300 hover:bg-white/5"}`}
              >
                {t.title || `قسمت ${t.episode_number} — ${t.series_title || ""}`}
                {Number(form.object_id) === t.id && (
                  <span className="ms-auto text-xs text-red-300">انتخاب شد ✓</span>
                )}
              </button>
            </li>
          ))}
        </ul>
      )}
      <div className="grid grid-cols-2 gap-4">
        <Field label="کیفیت">
          <input value={form.quality} onChange={set("quality")} className={inputCls} />
        </Field>
        <Field label="عنوان نمایشی">
          <input value={form.title} onChange={set("title")} className={inputCls} />
        </Field>
        <Field label="زبان">
          <input value={form.language} onChange={set("language")} className={inputCls} />
        </Field>
        <Field label="حجم">
          <input
            value={form.size}
            onChange={set("size")}
            className={inputCls}
            placeholder="1.4 GB"
          />
        </Field>
      </div>
      <Field label="لینک دانلود *">
        <input
          value={form.url}
          dir="ltr"
          onChange={set("url")}
          className={inputCls}
          placeholder="https://..."
        />
      </Field>
      <div className="flex flex-wrap gap-5">
        <label className="flex items-center gap-2 text-sm text-zinc-300">
          <input
            type="checkbox"
            checked={form.subtitle}
            onChange={set("subtitle")}
            className="h-4 w-4 accent-red-600"
          />{" "}
          زیرنویس دارد
        </label>
        <label className="flex items-center gap-2 text-sm text-zinc-300">
          <input
            type="checkbox"
            checked={form.is_vip}
            onChange={set("is_vip")}
            className="h-4 w-4 accent-red-600"
          />{" "}
          فقط VIP
        </label>
        <label className="flex items-center gap-2 text-sm text-zinc-300">
          <input
            type="checkbox"
            checked={form.is_active}
            onChange={set("is_active")}
            className="h-4 w-4 accent-red-600"
          />{" "}
          فعال
        </label>
      </div>
      <div className="flex gap-2 pt-1">
        <PrimaryBtn onClick={onSave} disabled={saving || !form.object_id || !form.url}>
          {saving && <Loader2 className="h-4 w-4 animate-spin" />} ذخیره
        </PrimaryBtn>
        <GhostBtn onClick={onCancel}>انصراف</GhostBtn>
      </div>
    </div>
  );
}
