"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Flame, Award, Send, ExternalLink, Play, Bookmark, Download } from "lucide-react";
import { apiFetch, downloadFile, formatUsd } from "@/lib/api";
import { bi } from "@/lib/i18n";
import { useWebAuth } from "@/components/auth-provider";
import { Badge } from "@/components/ui";
import { PageSkeleton } from "@/components/skeletons";

export default function MyLearningPage() {
  const { user, loading, locale, t } = useWebAuth();
  const [data, setData] = useState<any>(null);
  const [certs, setCerts] = useState<any[]>([]);
  const [orders, setOrders] = useState<any[]>([]);
  const [bookmarks, setBookmarks] = useState<any[]>([]);
  const [tab, setTab] = useState<"active" | "certs" | "orders" | "bookmarks">("active");
  const [tgLink, setTgLink] = useState("");
  const [errMsg, setErrMsg] = useState("");

  useEffect(() => {
    if (!user) return;
    Promise.all([
      apiFetch("/api/v1/learning"),
      apiFetch("/api/v1/certificates"),
      apiFetch("/api/v1/orders"),
      apiFetch("/api/v1/learning/bookmarks"),
    ]).then(([l, c, o, b]) => {
      setData(l);
      setCerts(c || []);
      setOrders(o || []);
      setBookmarks(b || []);
    });
  }, [user]);

  const handleLinkTelegram = async () => {
    const res = await apiFetch("/api/v1/telegram/links", { method: "POST" });
    setTgLink(res.deep_link);
  };

  const handleDownloadCert = async (id: string, code: string) => {
    try {
      await downloadFile(`/api/v1/certificates/${id}/pdf`, `${code}.pdf`);
    } catch (e: any) {
      setErrMsg(e.message);
    }
  };

  const handleDownloadReceipt = async (id: string, docNo: string) => {
    try {
      await downloadFile(`/api/v1/orders/${id}/pdf`, `${docNo || "receipt"}.pdf`);
    } catch (e: any) {
      setErrMsg(e.message);
    }
  };

  if (loading) return <PageSkeleton />;
  if (!user) {
    return (
      <div className="max-w-lg mx-auto px-4 py-16 text-center space-y-4">
        <h1 className="text-2xl font-bold khmer-safe">{t("My Learning")}</h1>
        <p className="text-sm text-fg-muted">Please sign in to access your enrolled courses, study streak, and certificates.</p>
        <Link href="/login?next=/my-learning" className="inline-flex h-11 px-6 rounded-xl bg-primary text-primary-fg font-semibold text-sm items-center khmer-safe">
          {t("Sign In")}
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto px-4 py-8 space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl md:text-3xl font-extrabold khmer-safe">{t("My Learning")}</h1>
          <p className="text-sm text-fg-muted">{user.full_name} · {user.email}</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="rounded-2xl border border-warning/30 bg-warning-soft text-warning px-4 py-2.5 flex items-center gap-2 font-bold tabular-nums">
            <Flame className="w-5 h-5" />
            <span>{data?.streak_days ?? user.streak_days}</span>
            <span className="text-xs font-medium khmer-safe">{t("Day Study Streak")}</span>
          </div>
          <button
            type="button"
            onClick={handleLinkTelegram}
            className="h-11 px-4 rounded-xl border border-border bg-card hover:bg-muted text-sm font-medium inline-flex items-center gap-2 whitespace-nowrap khmer-safe"
          >
            <Send className="w-4 h-4 text-primary" /> {t("Link Telegram Bot")}
          </button>
        </div>
      </div>

      {errMsg && <div className="rounded-xl bg-danger-soft text-danger px-4 py-2 text-xs">{errMsg}</div>}

      {tgLink && (
        <div className="rounded-xl border border-info/30 bg-info-soft text-info px-4 py-3 text-sm flex flex-wrap items-center justify-between gap-2">
          <span>Open this deep link in Telegram to link your account for /mycourses &amp; streak reminders:</span>
          <a href={tgLink} target="_blank" rel="noreferrer" className="font-semibold underline inline-flex items-center gap-1">
            {tgLink} <ExternalLink className="w-3.5 h-3.5" />
          </a>
        </div>
      )}

      <div className="flex flex-wrap gap-1 border-b border-border">
        {([
          ["active", t("Active Courses")],
          ["bookmarks", `${t("Bookmarks")} (${bookmarks.length})`],
          ["certs", `${t("Certificates")} (${certs.length})`],
          ["orders", `${t("Orders")} (${orders.length})`],
        ] as const).map(([k, label]) => (
          <button
            key={k}
            type="button"
            onClick={() => setTab(k)}
            className={`px-4 py-2.5 text-sm font-semibold border-b-2 transition whitespace-nowrap khmer-safe ${
              tab === k ? "border-primary text-primary" : "border-transparent text-fg-muted hover:text-fg"
            }`}
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "active" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {(data?.courses || []).length === 0 ? (
            <div className="col-span-2 rounded-2xl border border-border bg-card p-10 text-center space-y-3">
              <div className="text-fg-muted khmer-safe">{t("No courses found")}</div>
              <Link href="/" className="inline-flex h-10 px-5 rounded-xl bg-primary text-primary-fg text-sm font-semibold items-center khmer-safe">
                {t("Catalog")}
              </Link>
            </div>
          ) : (
            (data?.courses || []).map((c: any) => (
              <div key={c.enrollment_id} className="rounded-2xl border border-border bg-card p-5 space-y-4">
                <div className="flex items-start justify-between gap-2">
                  <h2 className="font-bold text-base khmer-safe">{bi(c.title_en, c.title_kh, locale)}</h2>
                  <Badge tone={c.status === "completed" ? "success" : "info"} dot>{c.status}</Badge>
                </div>
                <div className="space-y-1.5">
                  <div className="h-2 rounded-full bg-muted overflow-hidden">
                    <div className="h-full bg-primary transition-all" style={{ width: `${Math.min(100, Number(c.progress_pct))}%` }} />
                  </div>
                  <div className="text-xs text-fg-muted tabular-nums">{t("Progress")}: {c.progress_pct}%</div>
                </div>
                <div className="flex flex-wrap gap-2">
                  <Link href={`/learn/${c.slug}`} className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe">
                    <Play className="w-3.5 h-3.5" /> {t("Continue Learning")}
                  </Link>
                  {c.certificate_id && (
                    <button
                      type="button"
                      onClick={() => handleDownloadCert(c.certificate_id, c.certificate_code)}
                      className="h-9 px-4 rounded-lg border border-success/40 bg-success-soft text-success text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe"
                    >
                      <Award className="w-3.5 h-3.5" /> {t("Download Certificate")}
                    </button>
                  )}
                </div>
              </div>
            ))
          )}
        </div>
      )}

      {tab === "bookmarks" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {bookmarks.length === 0 ? (
            <div className="col-span-2 rounded-2xl border border-border bg-card p-8 text-center text-sm text-fg-muted">
              No bookmarked lessons yet.
            </div>
          ) : (
            bookmarks.map((b) => (
              <Link
                key={b.id}
                href={`/learn/${b.course_slug}`}
                className="rounded-2xl border border-border bg-card p-4 hover:border-primary/40 transition flex items-start justify-between gap-3"
              >
                <div className="space-y-1 min-w-0">
                  <div className="font-bold text-sm truncate khmer-safe">{bi(b.lesson_title_en, b.lesson_title_kh, locale)}</div>
                  <div className="text-xs text-fg-muted truncate khmer-safe">{bi(b.course_title_en, b.course_title_kh, locale)}</div>
                </div>
                <Bookmark className="w-4 h-4 text-warning fill-current shrink-0 mt-0.5" />
              </Link>
            ))
          )}
        </div>
      )}

      {tab === "certs" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {certs.map((c) => (
            <div key={c.id} className="rounded-2xl border border-border bg-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="font-mono text-xs font-semibold text-primary">{c.certificate_code}</span>
                <Badge tone={c.status === "issued" ? "success" : "danger"}>{c.status}</Badge>
              </div>
              <div className="font-bold khmer-safe">{bi(c.course_title_en, c.course_title_kh, locale)}</div>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => handleDownloadCert(c.id, c.certificate_code)}
                  className="h-9 px-3.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe"
                >
                  <Award className="w-3.5 h-3.5" /> PDF
                </button>
                <Link href={`/verify/${c.certificate_code}`} className="h-9 px-3.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe">
                  {t("Verify Certificate")}
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab === "orders" && (
        <div className="rounded-2xl border border-border bg-card overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs font-semibold text-fg-muted">
                <th className="p-3 khmer-safe">{t("Order No.")}</th>
                <th className="p-3 khmer-safe">{t("Course")}</th>
                <th className="p-3 khmer-safe">{t("Method")}</th>
                <th className="p-3 khmer-safe">{t("Amount")}</th>
                <th className="p-3 khmer-safe">{t("Status")}</th>
                <th className="p-3 text-right khmer-safe">{t("Receipt")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {orders.map((o) => (
                <tr key={o.id}>
                  <td className="p-3 font-mono text-xs">{o.doc_no}</td>
                  <td className="p-3">{o.course_title}</td>
                  <td className="p-3 uppercase text-xs">{o.payment_method}</td>
                  <td className="p-3 font-semibold">{formatUsd(o.amount_usd)}</td>
                  <td className="p-3"><Badge tone={o.status === "paid" ? "success" : o.status === "pending" ? "warning" : "danger"}>{o.status}</Badge></td>
                  <td className="p-3 text-right">
                    <button
                      type="button"
                      onClick={() => handleDownloadReceipt(o.id, o.doc_no)}
                      className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1"
                    >
                      <Download className="w-3 h-3" /> PDF
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
