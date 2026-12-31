"use client";
import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { QRCodeSVG } from "qrcode.react";
import { Play, Lock, CheckCircle2, Award, Star, ArrowLeft, QrCode, Building2, FileText, ChevronDown, Upload } from "lucide-react";
import { apiFetch, formatDuration, formatKhr, formatUsd } from "@/lib/api";
import { bi } from "@/lib/i18n";
import { useWebAuth } from "@/components/auth-provider";
import { HlsPlayer } from "@/components/hls-player";
import { Badge, Modal } from "@/components/ui";
import { PageSkeleton } from "@/components/skeletons";

export default function CourseDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const router = useRouter();
  const { user, locale, currency, t } = useWebAuth();
  const [course, setCourse] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  // Checkout modal
  const [checkoutOpen, setCheckoutOpen] = useState(false);
  const [couponCode, setCouponCode] = useState("");
  const [couponInfo, setCouponInfo] = useState<any>(null);
  const [order, setOrder] = useState<any>(null);
  const [payBusy, setPayBusy] = useState(false);
  const [payMsg, setPayMsg] = useState("");
  const [bankRef, setBankRef] = useState("");
  const [bankName, setBankName] = useState("ABA Bank");
  const [bankSlipId, setBankSlipId] = useState<string | null>(null);
  const [bankSlipName, setBankSlipName] = useState("");

  // Reviews & FAQs
  const [revRating, setRevRating] = useState(5);
  const [revComment, setRevComment] = useState("");
  const [revMsg, setRevMsg] = useState("");
  const [openFaq, setOpenFaq] = useState<string | null>(null);

  // Preview modal
  const [previewInfo, setPreviewInfo] = useState<any>(null);

  const loadCourse = () =>
    apiFetch(`/api/v1/catalog/${slug}`)
      .then(setCourse)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));

  useEffect(() => {
    loadCourse();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [slug]);

  const openPreview = async (lessonId: string) => {
    try {
      const data = await apiFetch(`/api/v1/videos/${lessonId}/playback-url`);
      setPreviewInfo(data);
    } catch (e: any) {
      setError(e.message);
    }
  };

  const applyCoupon = async () => {
    if (!couponCode.trim() || !course) return;
    setPayMsg("");
    try {
      const res = await apiFetch("/api/v1/coupons/validate", {
        method: "POST",
        body: JSON.stringify({ code: couponCode.trim(), course_id: course.id }),
      });
      setCouponInfo(res);
    } catch (e: any) {
      setCouponInfo(null);
      setPayMsg(e.message);
    }
  };

  const handleCheckout = async (method: "khqr" | "free" | "manual_bank") => {
    if (!user) {
      router.push(`/login?next=/courses/${slug}`);
      return;
    }
    setPayBusy(true);
    setPayMsg("");
    try {
      const res = await apiFetch("/api/v1/orders/checkout", {
        method: "POST",
        body: JSON.stringify({
          course_id: course.id,
          payment_method: method,
          coupon_code: couponInfo?.code || undefined,
          currency,
        }),
      });
      if (res.unlocked) {
        router.push(`/learn/${slug}`);
        return;
      }
      setOrder(res);
      setCheckoutOpen(true);
    } catch (e: any) {
      setPayMsg(e.message);
    } finally {
      setPayBusy(false);
    }
  };

  const handleSandboxConfirm = async () => {
    if (!order) return;
    setPayBusy(true);
    setPayMsg("");
    try {
      await apiFetch(`/api/v1/payments/khqr/${order.order_id}/sandbox-confirm`, { method: "POST" });
      setCheckoutOpen(false);
      router.push(`/learn/${slug}`);
    } catch (e: any) {
      setPayMsg(e.message);
    } finally {
      setPayBusy(false);
    }
  };

  const handleUploadSlip = async (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("owner_entity", "bank_transfer_proofs");
    if (order?.order_id) fd.append("owner_id", order.order_id);
    setPayBusy(true);
    setPayMsg("");
    try {
      const res = await apiFetch("/api/v1/attachments", { method: "POST", body: fd });
      setBankSlipId(res.id);
      setBankSlipName(res.file_name);
    } catch (e: any) {
      setPayMsg(e.message);
    } finally {
      setPayBusy(false);
    }
  };

  const handleBankProof = async () => {
    if (!order || !bankRef.trim()) return;
    setPayBusy(true);
    setPayMsg("");
    try {
      await apiFetch("/api/v1/payments/bank-proofs", {
        method: "POST",
        body: JSON.stringify({
          order_id: order.order_id,
          bank_name: bankName,
          transfer_ref: bankRef.trim(),
          transfer_amount: order.amount_usd,
          transfer_currency: "USD",
          proof_attachment_id: bankSlipId || undefined,
        }),
      });
      setPayMsg("Bank transfer proof submitted! Finance will approve shortly.");
    } catch (e: any) {
      setPayMsg(e.message);
    } finally {
      setPayBusy(false);
    }
  };

  const handleSubmitReview = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!course) return;
    setRevMsg("");
    try {
      await apiFetch("/api/v1/courses/reviews", {
        method: "POST",
        body: JSON.stringify({ course_id: course.id, rating: revRating, comment: revComment.trim() }),
      });
      setRevComment("");
      setRevMsg("Thank you for your review!");
      await loadCourse();
    } catch (err: any) {
      setRevMsg(err.message);
    }
  };

  if (loading) return <PageSkeleton />;
  if (!course) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 text-center space-y-4">
        <div className="text-danger font-semibold">{error || "Course not found"}</div>
        <Link href="/" className="text-primary underline khmer-safe">{t("Back to Catalog")}</Link>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 py-8 space-y-8">
      <Link href="/" className="inline-flex items-center gap-1.5 text-sm text-fg-muted hover:text-primary khmer-safe">
        <ArrowLeft className="w-4 h-4" /> {t("Back to Catalog")}
      </Link>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8 items-start">
        {/* Left Main Content */}
        <div className="lg:col-span-2 space-y-6">
          <div className="rounded-3xl border border-border bg-card p-6 md:p-8 space-y-4">
            <div className="flex flex-wrap items-center gap-2">
              <Badge tone="info">{course.category ? bi(course.category.name_en, course.category.name_kh, locale) : "Academy"}</Badge>
              <Badge tone="neutral">{t(course.level.charAt(0).toUpperCase() + course.level.slice(1))}</Badge>
              <span className="inline-flex items-center gap-1 text-sm font-semibold text-warning tabular-nums">
                <Star className="w-4 h-4 fill-current" /> {course.avg_rating}
              </span>
            </div>
            <h1 className="text-2xl md:text-4xl font-extrabold leading-tight khmer-safe">
              {bi(course.title_en, course.title_kh, locale)}
            </h1>
            <p className="text-fg-muted text-base khmer-safe">
              {bi(course.summary_en, course.summary_kh, locale)}
            </p>
            {(course.description_en || course.description_kh) && (
              <p className="text-sm text-fg-muted khmer-safe pt-2 border-t border-border">
                {bi(course.description_en, course.description_kh, locale)}
              </p>
            )}
          </div>

          {/* Syllabus */}
          <div className="rounded-2xl border border-border bg-card overflow-hidden">
            <div className="px-6 py-4 border-b border-border flex items-center justify-between">
              <h2 className="text-lg font-bold khmer-safe">{t("Syllabus")}</h2>
              <span className="text-xs text-fg-muted tabular-nums">{course.modules?.length || 0} modules</span>
            </div>
            <div className="divide-y divide-border">
              {(course.modules || []).map((mod: any) => (
                <div key={mod.id} className="p-4 space-y-2">
                  <div className="font-semibold text-sm khmer-safe">{bi(mod.title_en, mod.title_kh, locale)}</div>
                  <div className="space-y-1.5">
                    {(mod.lessons || []).map((l: any) => (
                      <div key={l.id} className="flex items-center justify-between gap-2 px-3 py-2 rounded-xl bg-muted/60 text-sm">
                        <div className="flex items-center gap-2.5 min-w-0">
                          {l.type === "video" ? <Play className="w-4 h-4 text-primary shrink-0" /> : <FileText className="w-4 h-4 text-fg-muted shrink-0" />}
                          <span className="truncate khmer-safe">{bi(l.title_en, l.title_kh, locale)}</span>
                        </div>
                        <div className="flex items-center gap-2 shrink-0">
                          <span className="text-xs text-fg-muted tabular-nums">{formatDuration(l.duration_secs)}</span>
                          {l.is_free_preview && l.type === "video" ? (
                            <button
                              type="button"
                              onClick={() => openPreview(l.id)}
                              className="px-2.5 py-1 rounded-full bg-success-soft text-success text-xs font-semibold hover:opacity-80 whitespace-nowrap khmer-safe"
                            >
                              {t("Free Preview")}
                            </button>
                          ) : (
                            <Lock className="w-3.5 h-3.5 text-fg-muted" />
                          )}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Instructor Card */}
          <div className="rounded-2xl border border-border bg-card p-6 space-y-2">
            <div className="text-xs uppercase tracking-wider font-semibold text-primary khmer-safe">{t("Instructor")}</div>
            <div className="text-lg font-bold">{course.instructor?.full_name}</div>
            <div className="text-sm font-medium text-fg-muted khmer-safe">{bi(course.instructor?.headline_en, course.instructor?.headline_kh, locale)}</div>
            <p className="text-sm text-fg-muted khmer-safe">{bi(course.instructor?.bio_en, course.instructor?.bio_kh, locale)}</p>
          </div>

          {/* Student Reviews */}
          <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold khmer-safe">{t("Reviews")}</h2>
              <span className="inline-flex items-center gap-1 text-sm font-semibold text-warning tabular-nums">
                <Star className="w-4 h-4 fill-current" /> {course.avg_rating} ({course.reviews?.length || 0})
              </span>
            </div>
            {(course.reviews || []).length === 0 ? (
              <p className="text-sm text-fg-muted">No reviews yet.</p>
            ) : (
              <div className="space-y-3">
                {(course.reviews || []).map((r: any) => (
                  <div key={r.id} className="rounded-xl bg-muted/60 p-4 space-y-1">
                    <div className="flex items-center justify-between text-xs">
                      <span className="font-semibold text-fg">{r.user_name || "Learner"}</span>
                      <span className="text-warning font-bold tabular-nums">{"★".repeat(r.rating)}</span>
                    </div>
                    {r.comment && <p className="text-sm text-fg-muted khmer-safe">{r.comment}</p>}
                  </div>
                ))}
              </div>
            )}
            {course.enrolled && (
              <form onSubmit={handleSubmitReview} className="pt-4 border-t border-border space-y-3">
                <div className="text-xs font-semibold text-fg-muted khmer-safe">{t("Write a Review")}</div>
                <div className="flex items-center gap-1.5">
                  {[1, 2, 3, 4, 5].map((n) => (
                    <button
                      key={n}
                      type="button"
                      onClick={() => setRevRating(n)}
                      className={`p-1 rounded ${n <= revRating ? "text-warning" : "text-fg-muted/40"}`}
                      aria-label={`Rate ${n}`}
                    >
                      <Star className={`w-5 h-5 ${n <= revRating ? "fill-current" : ""}`} />
                    </button>
                  ))}
                </div>
                <textarea
                  rows={2}
                  value={revComment}
                  onChange={(e) => setRevComment(e.target.value)}
                  placeholder={t("Share your experience...")}
                  className="w-full p-3 rounded-xl border border-border bg-bg text-sm khmer-safe"
                />
                {revMsg && <div className="text-xs text-success font-medium">{revMsg}</div>}
                <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">
                  {t("Submit Review")}
                </button>
              </form>
            )}
          </div>

          {/* FAQs Accordion */}
          {(course.faqs || []).length > 0 && (
            <div className="rounded-2xl border border-border bg-card overflow-hidden">
              <div className="px-6 py-4 border-b border-border">
                <h2 className="text-lg font-bold khmer-safe">{t("FAQs")}</h2>
              </div>
              <div className="divide-y divide-border">
                {(course.faqs || []).map((f: any) => {
                  const isOpen = openFaq === f.id;
                  return (
                    <div key={f.id}>
                      <button
                        type="button"
                        onClick={() => setOpenFaq(isOpen ? null : f.id)}
                        className="w-full px-6 py-4 flex items-center justify-between gap-3 text-left text-sm font-semibold hover:bg-muted/40 khmer-safe"
                      >
                        <span>{bi(f.question_en, f.question_kh, locale)}</span>
                        <ChevronDown className={`w-4 h-4 shrink-0 transition-transform ${isOpen ? "rotate-180" : ""}`} />
                      </button>
                      {isOpen && (
                        <div className="px-6 pb-4 text-sm text-fg-muted khmer-safe">
                          {bi(f.answer_en, f.answer_kh, locale)}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Right Sticky Checkout Card */}
        <aside className="rounded-2xl border border-border bg-card p-6 shadow-md space-y-4 lg:sticky lg:top-24">
          <div className="space-y-1">
            {course.is_free ? (
              <div className="text-3xl font-extrabold text-success khmer-safe">{t("Free")}</div>
            ) : (
              <div className="tabular-nums">
                <div className="text-3xl font-extrabold">
                  {couponInfo ? formatUsd(couponInfo.amount_usd) : formatUsd(course.price_usd)}
                </div>
                <div className="text-sm text-fg-muted">
                  ≈ {couponInfo ? formatKhr(couponInfo.amount_khr) : formatKhr(course.amount_khr)}
                </div>
              </div>
            )}
          </div>

          {course.enrolled ? (
            <Link
              href={`/learn/${course.slug}`}
              className="w-full h-11 rounded-xl bg-success text-white font-semibold text-sm flex items-center justify-center gap-2 hover:opacity-90 transition khmer-safe"
            >
              <CheckCircle2 className="w-4 h-4" /> {t("Continue Learning")} ({course.enrollment_progress_pct}%)
            </Link>
          ) : course.is_free ? (
            <button
              type="button"
              disabled={payBusy}
              onClick={() => handleCheckout("free")}
              className="w-full h-11 rounded-xl bg-primary text-primary-fg font-semibold text-sm hover:opacity-90 transition khmer-safe"
            >
              {t("Enroll Free")}
            </button>
          ) : (
            <div className="space-y-3">
              <div className="flex gap-2">
                <input
                  value={couponCode}
                  onChange={(e) => setCouponCode(e.target.value.toUpperCase())}
                  placeholder={t("Coupon code")}
                  className="flex-1 h-9 px-3 rounded-lg border border-border bg-bg text-sm"
                />
                <button
                  type="button"
                  onClick={applyCoupon}
                  className="h-9 px-3.5 rounded-lg border border-primary text-primary text-xs font-semibold hover:bg-accent khmer-safe whitespace-nowrap"
                >
                  {t("Apply")}
                </button>
              </div>
              {couponInfo && (
                <div className="rounded-lg border border-success/25 bg-success-soft text-success px-3 py-2 text-xs tabular-nums">
                  {couponInfo.code} applied: −{formatUsd(couponInfo.discount_usd)}
                </div>
              )}
              <button
                type="button"
                disabled={payBusy}
                onClick={() => handleCheckout("khqr")}
                className="w-full h-11 rounded-xl bg-primary text-primary-fg font-semibold text-sm flex items-center justify-center gap-2 hover:opacity-90 transition khmer-safe"
              >
                <QrCode className="w-4 h-4" /> {t("Buy with Bakong KHQR")}
              </button>
            </div>
          )}

          {payMsg && <div className="text-xs text-danger">{payMsg}</div>}

          <div className="pt-4 border-t border-border space-y-2 text-xs text-fg-muted">
            <div className="flex items-center gap-2"><Award className="w-4 h-4 text-primary" /> <span className="khmer-safe">{t("Certificate Included")}</span></div>
            <div className="flex items-center gap-2"><QrCode className="w-4 h-4 text-success" /> <span className="khmer-safe">{t("Instant Bakong KHQR Unlock")}</span></div>
          </div>
        </aside>
      </div>

      {/* Bakong KHQR Checkout Modal */}
      <Modal open={checkoutOpen} onClose={() => setCheckoutOpen(false)} title="Bakong KHQR Checkout">
        {order && (
          <div className="space-y-4">
            <div className="flex items-center justify-between text-sm bg-muted rounded-xl p-3 tabular-nums">
              <span className="text-fg-muted">{order.doc_no}</span>
              <span className="font-bold">{formatUsd(order.amount_usd)} / {formatKhr(order.amount_khr)}</span>
            </div>
            <div className="flex flex-col items-center p-4 rounded-2xl border-2 border-primary/30 bg-white text-slate-900">
              <div className="text-xs font-bold tracking-widest text-rose-600 mb-2">BAKONG KHQR</div>
              <QRCodeSVG value={order.qr_payload || order.doc_no} size={180} />
              <div className="text-xs text-slate-500 mt-2 tabular-nums">Ref: {order.khqr_ref?.slice(0, 14)}…</div>
            </div>
            {order.sandbox_mode && (
              <button
                type="button"
                disabled={payBusy}
                onClick={handleSandboxConfirm}
                className="w-full h-11 rounded-xl bg-success text-white font-semibold text-sm hover:opacity-90 transition khmer-safe"
              >
                {t("Simulate Paid (Sandbox)")}
              </button>
            )}
            <div className="pt-3 border-t border-border space-y-2">
              <div className="text-xs font-semibold text-fg-muted flex items-center gap-1.5 khmer-safe">
                <Building2 className="w-3.5 h-3.5" /> {t("Submit Bank Transfer Slip")}
              </div>
              <div className="flex gap-2">
                <input value={bankName} onChange={(e) => setBankName(e.target.value)} placeholder="Bank name" className="w-1/3 h-9 px-2.5 rounded-lg border border-border bg-bg text-xs" />
                <input value={bankRef} onChange={(e) => setBankRef(e.target.value)} placeholder="Transfer ref" className="flex-1 h-9 px-2.5 rounded-lg border border-border bg-bg text-xs" />
              </div>
              <label className="flex items-center justify-center gap-2 h-9 px-3 rounded-lg border border-dashed border-border hover:bg-muted cursor-pointer text-xs text-fg-muted">
                <Upload className="w-3.5 h-3.5 text-primary" />
                <span className="truncate">{bankSlipName || t("Upload Transfer Slip")}</span>
                <input type="file" accept="image/*,.pdf" className="hidden" onChange={(e) => e.target.files?.[0] && handleUploadSlip(e.target.files[0])} />
              </label>
              <button type="button" onClick={handleBankProof} className="w-full h-9 rounded-lg border border-border hover:bg-muted text-xs font-medium khmer-safe">
                {t("Submit Reference")}
              </button>
            </div>
            {payMsg && <div className="text-xs text-info">{payMsg}</div>}
          </div>
        )}
      </Modal>

      {/* Free Preview Modal */}
      <Modal open={!!previewInfo} onClose={() => setPreviewInfo(null)} title={t("Free Preview")} maxWidth="max-w-2xl">
        {previewInfo && (
          <div className="space-y-3">
            <HlsPlayer
              src={previewInfo.hls_url}
              title={bi(previewInfo.title_en, previewInfo.title_kh, locale)}
              provider={previewInfo.provider}
              expiresInSecs={previewInfo.expires_in_secs}
            />
          </div>
        )}
      </Modal>
    </div>
  );
}
