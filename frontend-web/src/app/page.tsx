"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Search, Star, Award, ShieldCheck, Users, BookOpen, Sparkles, Clock } from "lucide-react";
import { apiFetch, formatDuration, formatKhr, formatUsd } from "@/lib/api";
import { bi } from "@/lib/i18n";
import { useWebAuth } from "@/components/auth-provider";
import { Badge, Select } from "@/components/ui";
import { CatalogSkeleton } from "@/components/skeletons";

export default function CatalogPage() {
  const { locale, currency, t } = useWebAuth();
  const [storefront, setStorefront] = useState<any>(null);
  const [courses, setCourses] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [q, setQ] = useState("");
  const [catSlug, setCatSlug] = useState("");
  const [level, setLevel] = useState("");
  const [priceType, setPriceType] = useState("");

  useEffect(() => {
    apiFetch("/api/v1/public/storefront")
      .then((d) => {
        setStorefront(d);
        setCourses(d.featured_courses || []);
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!storefront) return;
    const params = new URLSearchParams();
    if (q.trim()) params.set("q", q.trim());
    if (catSlug) params.set("category", catSlug);
    if (level) params.set("level", level);
    if (priceType === "free") params.set("is_free", "true");
    if (priceType === "paid") params.set("is_free", "false");
    apiFetch(`/api/v1/catalog?${params.toString()}`).then((res) => setCourses(res.items || []));
  }, [q, catSlug, level, priceType, storefront]);

  if (loading) return <CatalogSkeleton />;

  const promo = storefront?.active_promos?.[0];

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      {/* Hero Banner */}
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-slate-900 via-sky-950 to-slate-900 text-white p-8 md:p-12 shadow-xl">
        <div className="relative z-10 max-w-3xl space-y-4">
          {promo && (
            <span className="inline-flex items-center gap-1.5 rounded-full bg-sky-500/20 border border-sky-400/30 px-3 py-1 text-xs font-semibold text-sky-200">
              <Sparkles className="w-3.5 h-3.5" />
              {locale === "km"
                ? `ប្រើកូដ ${promo.code} បញ្ចុះតម្លៃ ${promo.discount_value}%`
                : `Use coupon ${promo.code} for ${promo.discount_value}% off paid courses`}
            </span>
          )}
          <h1 className="text-3xl md:text-5xl font-extrabold tracking-tight leading-tight khmer-safe">
            {locale === "km"
              ? "រៀនជំនាញបច្ចេកវិទ្យា និងអាជីវកម្មជាមួយ ICT BMC"
              : "Master Practical Tech & Business Skills for Cambodia"}
          </h1>
          <p className="text-slate-300 text-base md:text-lg khmer-safe">
            {locale === "km"
              ? "វគ្គសិក្សាពីរភាសា (ខ្មែរ/អង់គ្លេស) វីដេអូ HLS កម្រិតខ្ពស់ ទូទាត់ភ្លាមៗតាម Bakong KHQR និងទទួលបានវិញ្ញាបនបត្រមាន QR ផ្ទៀងផ្ទាត់។"
              : "Bilingual EN/KH courses with adaptive HLS video, instant Bakong KHQR unlock, study streaks, and verifiable QR certificates."}
          </p>
          <div className="flex flex-wrap gap-3 pt-2">
            <div className="relative flex-1 min-w-[240px] max-w-md">
              <Search className="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder={t("Search courses...")}
                className="w-full h-11 pl-10 pr-4 rounded-xl bg-white/10 border border-white/20 text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-sky-400 text-sm"
              />
            </div>
            <Link
              href="/my-learning"
              className="h-11 px-5 rounded-xl bg-sky-500 hover:bg-sky-400 text-slate-950 font-semibold text-sm inline-flex items-center whitespace-nowrap shrink-0 khmer-safe transition"
            >
              {t("My Learning")}
            </Link>
          </div>
          <div className="grid grid-cols-3 gap-4 pt-6 max-w-lg text-sm">
            <div>
              <div className="text-2xl font-bold tabular-nums flex items-center gap-1.5">
                <BookOpen className="w-5 h-5 text-sky-400" />
                {storefront?.stats?.published_courses ?? 0}
              </div>
              <div className="text-slate-400 text-xs">{locale === "km" ? "វគ្គសិក្សា" : "Courses"}</div>
            </div>
            <div>
              <div className="text-2xl font-bold tabular-nums flex items-center gap-1.5">
                <Users className="w-5 h-5 text-emerald-400" />
                {storefront?.stats?.active_students ?? 0}
              </div>
              <div className="text-slate-400 text-xs">{locale === "km" ? "សិស្ស" : "Learners"}</div>
            </div>
            <div>
              <div className="text-2xl font-bold tabular-nums flex items-center gap-1.5">
                <ShieldCheck className="w-5 h-5 text-amber-400" />
                {storefront?.stats?.certificates_issued ?? 0}
              </div>
              <div className="text-slate-400 text-xs">{locale === "km" ? "វិញ្ញាបនបត្រ" : "Certificates"}</div>
            </div>
          </div>
        </div>
      </section>

      {/* Filters & Category Pills */}
      <section className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={() => setCatSlug("")}
            className={`h-9 px-4 rounded-full text-sm font-medium border whitespace-nowrap shrink-0 khmer-safe transition ${
              catSlug === "" ? "bg-primary text-primary-fg border-primary" : "bg-card border-border hover:bg-muted"
            }`}
          >
            {t("All Categories")}
          </button>
          {(storefront?.categories || []).map((cat: any) => (
            <button
              key={cat.slug}
              type="button"
              onClick={() => setCatSlug(cat.slug)}
              className={`h-9 px-4 rounded-full text-sm font-medium border whitespace-nowrap shrink-0 khmer-safe transition ${
                catSlug === cat.slug ? "bg-primary text-primary-fg border-primary" : "bg-card border-border hover:bg-muted"
              }`}
            >
              {bi(cat.name_en, cat.name_kh, locale)} ({cat.course_count})
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2 shrink-0">
          <Select
            value={level}
            onChange={setLevel}
            options={[
              { value: "", label: t("All Levels") },
              { value: "beginner", label: t("Beginner") },
              { value: "intermediate", label: t("Intermediate") },
              { value: "advanced", label: t("Advanced") },
            ]}
          />
          <Select
            value={priceType}
            onChange={setPriceType}
            options={[
              { value: "", label: t("All Price Types") },
              { value: "free", label: t("Free") },
              { value: "paid", label: t("Paid") },
            ]}
          />
        </div>
      </section>

      {/* Course Grid */}
      {courses.length === 0 ? (
        <div className="rounded-2xl border border-border bg-card p-12 text-center text-fg-muted khmer-safe">
          {t("No courses found")}
        </div>
      ) : (
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {courses.map((c) => (
            <Link
              key={c.id}
              href={`/courses/${c.slug}`}
              className="group flex flex-col rounded-2xl border border-border bg-card overflow-hidden hover:shadow-lg hover:border-primary/40 transition"
            >
              <div className="h-44 bg-gradient-to-br from-sky-600/20 via-indigo-600/10 to-slate-900/10 flex flex-col justify-between p-4 border-b border-border">
                <div className="flex items-center justify-between gap-2">
                  <Badge tone={c.is_free ? "success" : "info"}>
                    {c.is_free ? t("Free") : t(c.level.charAt(0).toUpperCase() + c.level.slice(1))}
                  </Badge>
                  <span className="inline-flex items-center gap-1 text-xs font-semibold text-warning tabular-nums">
                    <Star className="w-3.5 h-3.5 fill-current" /> {c.avg_rating}
                  </span>
                </div>
                <div className="text-xs text-fg-muted flex items-center gap-3">
                  <span className="inline-flex items-center gap-1 tabular-nums">
                    <Clock className="w-3.5 h-3.5" /> {formatDuration(c.total_duration_secs)}
                  </span>
                  <span className="inline-flex items-center gap-1 tabular-nums">
                    <Users className="w-3.5 h-3.5" /> {c.enrolled_count}
                  </span>
                  {c.certificate_enabled && (
                    <span className="inline-flex items-center gap-1 text-success">
                      <Award className="w-3.5 h-3.5" /> QR
                    </span>
                  )}
                </div>
              </div>

              <div className="flex-1 flex flex-col p-5 space-y-3">
                <div className="text-xs font-medium text-primary khmer-safe">
                  {c.category ? bi(c.category.name_en, c.category.name_kh, locale) : "ICT BMC"}
                </div>
                <h2 className="text-base font-bold leading-snug group-hover:text-primary transition khmer-safe line-clamp-2">
                  {bi(c.title_en, c.title_kh, locale)}
                </h2>
                <p className="text-sm text-fg-muted line-clamp-2 khmer-safe flex-1">
                  {bi(c.summary_en, c.summary_kh, locale)}
                </p>

                <div className="pt-3 border-t border-border flex items-center justify-between gap-2">
                  <div>
                    {c.is_free ? (
                      <span className="text-lg font-extrabold text-success khmer-safe">{t("Free")}</span>
                    ) : (
                      <div className="tabular-nums">
                        <div className="text-lg font-extrabold text-fg">
                          {currency === "USD" ? formatUsd(c.price_usd) : formatKhr(c.price_khr)}
                        </div>
                        <div className="text-xs text-fg-muted">
                          {currency === "USD" ? formatKhr(c.price_khr) : formatUsd(c.price_usd)}
                        </div>
                      </div>
                    )}
                  </div>
                  <span className="h-9 px-3.5 rounded-lg bg-accent text-primary text-xs font-semibold inline-flex items-center whitespace-nowrap shrink-0 khmer-safe group-hover:bg-primary group-hover:text-primary-fg transition">
                    {t("View Course")}
                  </span>
                </div>
              </div>
            </Link>
          ))}
        </section>
      )}
    </div>
  );
}
