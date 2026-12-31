"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { BookOpen, Plus, Trash2, Eye, EyeOff } from "lucide-react";
import { apiFetch, formatUsd } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, Modal, PageHeader, Section, Select } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function CoursesPage() {
  const { t } = useAdminAuth();
  const [tab, setTab] = useState<"courses" | "categories" | "reviews">("courses");
  const [courses, setCourses] = useState<any[] | null>(null);
  const [cats, setCats] = useState<any[]>([]);
  const [reviews, setReviews] = useState<any[]>([]);
  const [open, setOpen] = useState(false);
  const [catOpen, setCatOpen] = useState(false);
  const [form, setForm] = useState({ slug: "", title_en: "", title_kh: "", category_id: "", level: "beginner", price_usd: "0", is_free: true });
  const [catForm, setCatForm] = useState({ slug: "", name_en: "", name_kh: "", icon: "BookOpen", sort_order: "0" });
  const [err, setErr] = useState("");
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/courses"),
      apiFetch("/api/v1/categories"),
      apiFetch("/api/v1/courses/reviews").catch(() => []),
    ]).then(([c, ct, rv]) => {
      setCourses(c);
      setCats(ct);
      setReviews(rv || []);
      if (ct[0] && !form.category_id) setForm((f) => ({ ...f, category_id: ct[0].id }));
    });

  useEffect(() => { load(); }, []);

  const create = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      await apiFetch("/api/v1/courses", {
        method: "POST",
        body: JSON.stringify({ ...form, price_usd: form.is_free ? 0 : Number(form.price_usd) }),
      });
      setOpen(false);
      await load();
    } catch (ex: any) {
      setErr(ex.message);
    }
  };

  const createCategory = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    try {
      await apiFetch("/api/v1/categories", {
        method: "POST",
        body: JSON.stringify({ ...catForm, sort_order: Number(catForm.sort_order || 0) }),
      });
      setCatOpen(false);
      setCatForm({ slug: "", name_en: "", name_kh: "", icon: "BookOpen", sort_order: "0" });
      setMsg("Category created!");
      await load();
    } catch (ex: any) {
      setErr(ex.message);
    }
  };

  const deleteCategory = async (catId: string) => {
    setMsg("");
    try {
      await apiFetch(`/api/v1/categories/${catId}`, { method: "DELETE" });
      setMsg("Category deleted.");
      await load();
    } catch (ex: any) {
      setMsg(ex.message);
    }
  };

  const moderateReview = async (revId: string, publish: boolean) => {
    await apiFetch(`/api/v1/courses/reviews/${revId}/moderate`, {
      method: "POST",
      body: JSON.stringify({ is_published: publish }),
    });
    setMsg(publish ? "Review published." : "Review hidden.");
    await load();
  };

  if (!courses) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<BookOpen className="w-5 h-5" />}
        title={t("Course Builder")}
        subtitle="Manage bilingual EN/KH courses, categories, pricing & student review moderation"
        action={
          tab === "categories" ? (
            <button type="button" onClick={() => setCatOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-sm font-semibold inline-flex items-center gap-1.5 khmer-safe">
              <Plus className="w-4 h-4" /> {t("New Category")}
            </button>
          ) : (
            <button type="button" onClick={() => setOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-sm font-semibold inline-flex items-center gap-1.5 khmer-safe">
              <Plus className="w-4 h-4" /> {t("New Course")}
            </button>
          )
        }
      />

      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="flex flex-wrap gap-1 bg-muted p-1 rounded-xl w-fit">
        {([
          ["courses", `${t("Courses")} (${courses.length})`],
          ["categories", `${t("Categories")} (${cats.length})`],
          ["reviews", `${t("Reviews")} (${reviews.length})`],
        ] as const).map(([k, label]) => (
          <button key={k} type="button" onClick={() => setTab(k)} className={`px-4 py-1.5 rounded-lg text-xs font-semibold khmer-safe ${tab === k ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
            {label}
          </button>
        ))}
      </div>

      {tab === "courses" && (
        <Section title={`Catalog (${courses.length} courses)`} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Course (EN / KH)")}</th>
                  <th className="p-3 khmer-safe">{t("Category")}</th>
                  <th className="p-3 khmer-safe">{t("Level")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Price")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Enrolled")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {courses.map((c) => (
                  <tr key={c.id} className="hover:bg-muted/30">
                    <td className="p-3">
                      <div className="font-semibold">{c.title_en}</div>
                      <div className="text-xs text-fg-muted khmer-safe">{c.title_kh}</div>
                    </td>
                    <td className="p-3 text-xs">{c.category_name}</td>
                    <td className="p-3 capitalize text-xs">{c.level}</td>
                    <td className="p-3 text-right tabular-nums font-semibold">{c.is_free ? "Free" : formatUsd(c.price_usd)}</td>
                    <td className="p-3 text-right tabular-nums">{c.enrolled_count}</td>
                    <td className="p-3"><Badge tone={c.status === "published" ? "success" : c.status === "draft" ? "warning" : "neutral"}>{c.status}</Badge></td>
                    <td className="p-3 text-right">
                      <Link href={`/courses/${c.id}`} className="h-8 px-3 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center">
                        Edit Curriculum
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "categories" && (
        <Section title={t("Categories")} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Slug")}</th>
                  <th className="p-3 khmer-safe">{t("English Title")}</th>
                  <th className="p-3 khmer-safe">{t("Khmer Title")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Order")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {cats.map((ct) => (
                  <tr key={ct.id}>
                    <td className="p-3 font-mono text-xs">{ct.slug}</td>
                    <td className="p-3 font-medium">{ct.name_en}</td>
                    <td className="p-3 khmer-safe">{ct.name_kh}</td>
                    <td className="p-3 text-right tabular-nums">{ct.sort_order}</td>
                    <td className="p-3 text-right">
                      <button type="button" onClick={() => deleteCategory(ct.id)} className="h-7 px-2.5 rounded-lg border border-danger/30 text-danger hover:bg-danger-soft inline-flex items-center gap-1 text-xs">
                        <Trash2 className="w-3 h-3" /> Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "reviews" && (
        <Section title={t("Reviews")} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Course")}</th>
                  <th className="p-3 khmer-safe">{t("Student")}</th>
                  <th className="p-3 khmer-safe">{t("Rating")}</th>
                  <th className="p-3 khmer-safe">{t("Comment")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {reviews.map((r) => (
                  <tr key={r.id}>
                    <td className="p-3 text-xs font-medium">{r.course_title}</td>
                    <td className="p-3 text-xs">{r.student_name}</td>
                    <td className="p-3 text-warning font-bold tabular-nums">{r.rating} ★</td>
                    <td className="p-3 text-xs text-fg-muted max-w-xs truncate khmer-safe">{r.comment || "—"}</td>
                    <td className="p-3"><Badge tone={r.is_published ? "success" : "neutral"}>{r.is_published ? "Published" : "Hidden"}</Badge></td>
                    <td className="p-3 text-right">
                      <button
                        type="button"
                        onClick={() => moderateReview(r.id, !r.is_published)}
                        className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1"
                      >
                        {r.is_published ? <><EyeOff className="w-3 h-3" /> Hide</> : <><Eye className="w-3 h-3" /> Publish</>}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title={t("New Course")}>
        <form onSubmit={create} className="space-y-3">
          <input required placeholder={t("course-slug")} value={form.slug} onChange={(e) => setForm({ ...form, slug: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required placeholder={t("English Title")} value={form.title_en} onChange={(e) => setForm({ ...form, title_en: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required placeholder={t("Khmer Title")} value={form.title_kh} onChange={(e) => setForm({ ...form, title_kh: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
          <div className="flex gap-2">
            <Select value={form.category_id} onChange={(v) => setForm({ ...form, category_id: v })} options={cats.map((ct) => ({ value: ct.id, label: ct.name_en }))} />
            <Select value={form.level} onChange={(v) => setForm({ ...form, level: v })} options={[{ value: "beginner", label: "Beginner" }, { value: "intermediate", label: "Intermediate" }, { value: "advanced", label: "Advanced" }]} />
          </div>
          <div className="flex items-center gap-3">
            <button type="button" onClick={() => setForm({ ...form, is_free: !form.is_free, price_usd: "0" })} className={`h-9 px-3 rounded-lg border text-xs font-semibold ${form.is_free ? "border-success/30 bg-success-soft text-success" : "border-border bg-muted"}`}>
              {form.is_free ? "Free Course" : "Paid Course"}
            </button>
            {!form.is_free && <input type="number" step="0.01" value={form.price_usd} onChange={(e) => setForm({ ...form, price_usd: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-bg text-sm w-32" />}
          </div>
          {err && <div className="text-xs text-danger">{err}</div>}
          <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </form>
      </Modal>

      <Modal open={catOpen} onClose={() => setCatOpen(false)} title={t("New Category")}>
        <form onSubmit={createCategory} className="space-y-3">
          <input required placeholder={t("category-slug")} value={catForm.slug} onChange={(e) => setCatForm({ ...catForm, slug: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required placeholder={t("English Title")} value={catForm.name_en} onChange={(e) => setCatForm({ ...catForm, name_en: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required placeholder={t("Khmer Title")} value={catForm.name_kh} onChange={(e) => setCatForm({ ...catForm, name_kh: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
          <input type="number" placeholder={t("Sort Order")} value={catForm.sort_order} onChange={(e) => setCatForm({ ...catForm, sort_order: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          {err && <div className="text-xs text-danger">{err}</div>}
          <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </form>
      </Modal>
    </div>
  );
}
