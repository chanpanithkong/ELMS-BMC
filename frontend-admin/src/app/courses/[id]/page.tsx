"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft, Plus, Upload, Play, FileText, HelpCircle, Download,
  ArrowUp, ArrowDown, Pencil, Trash2, Film,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, Modal, PageHeader, Section, Select } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function CourseDetailBuilderPage() {
  const { id } = useParams<{ id: string }>();
  const { t } = useAdminAuth();
  const [course, setCourse] = useState<any>(null);
  const [cats, setCats] = useState<any[]>([]);
  const [modEn, setModEn] = useState("");
  const [modKh, setModKh] = useState("");
  const [lesForm, setLesForm] = useState({ module_id: "", title_en: "", title_kh: "", type: "video", duration_secs: "600", is_free_preview: false });
  const [editCourseOpen, setEditCourseOpen] = useState(false);
  const [courseForm, setCourseForm] = useState<any>(null);
  const [editLesson, setEditLesson] = useState<any>(null);
  const [uploadedAsset, setUploadedAsset] = useState<any>(null);
  const [msg, setMsg] = useState("");

  const load = async () => {
    const [c, ct] = await Promise.all([apiFetch(`/api/v1/courses/${id}`), apiFetch("/api/v1/categories")]);
    setCourse(c);
    setCats(ct);
    if (c.modules?.[0] && !lesForm.module_id) setLesForm((f) => ({ ...f, module_id: c.modules[0].id }));
  };
  useEffect(() => { load(); }, [id]);

  const openEditCourse = () => {
    setCourseForm({
      category_id: course.category_id,
      slug: course.slug,
      title_en: course.title_en,
      title_kh: course.title_kh,
      summary_en: course.summary_en || "",
      summary_kh: course.summary_kh || "",
      description_en: course.description_en || "",
      description_kh: course.description_kh || "",
      level: course.level,
      price_usd: course.price_usd,
      is_free: course.is_free,
      thumbnail_url: course.thumbnail_url || "",
      certificate_enabled: course.certificate_enabled,
    });
    setEditCourseOpen(true);
  };

  const saveCourse = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch(`/api/v1/courses/${id}`, {
      method: "PATCH",
      body: JSON.stringify({
        ...courseForm,
        price_usd: courseForm.is_free ? 0 : Number(courseForm.price_usd || 0),
      }),
    });
    setEditCourseOpen(false);
    setMsg("Course details updated!");
    await load();
  };

  const addModule = async () => {
    if (!modEn.trim() || !modKh.trim()) return;
    await apiFetch("/api/v1/modules", { method: "POST", body: JSON.stringify({ course_id: id, title_en: modEn, title_kh: modKh, sort_order: course.modules?.length || 0 }) });
    setModEn(""); setModKh(""); setMsg("Module added!"); await load();
  };

  const moveModule = async (idx: number, dir: -1 | 1) => {
    const mods = [...(course.modules || [])];
    const target = idx + dir;
    if (target < 0 || target >= mods.length) return;
    [mods[idx], mods[target]] = [mods[target], mods[idx]];
    await apiFetch("/api/v1/modules/reorder", { method: "POST", body: JSON.stringify({ ordered_ids: mods.map((m) => m.id) }) });
    await load();
  };

  const addLesson = async () => {
    if (!lesForm.module_id || !lesForm.title_en.trim() || !lesForm.title_kh.trim()) return;
    await apiFetch("/api/v1/lessons", { method: "POST", body: JSON.stringify({ ...lesForm, duration_secs: Number(lesForm.duration_secs) }) });
    setLesForm((f) => ({ ...f, title_en: "", title_kh: "" })); setMsg("Lesson added!"); await load();
  };

  const moveLesson = async (mod: any, idx: number, dir: -1 | 1) => {
    const ls = [...(mod.lessons || [])];
    const target = idx + dir;
    if (target < 0 || target >= ls.length) return;
    [ls[idx], ls[target]] = [ls[target], ls[idx]];
    await apiFetch("/api/v1/lessons/reorder", { method: "POST", body: JSON.stringify({ ordered_ids: ls.map((l) => l.id) }) });
    await load();
  };

  const toggleLessonPreview = async (l: any) => {
    if (l.type === "quiz") return;
    await apiFetch(`/api/v1/lessons/${l.id}`, {
      method: "PATCH",
      body: JSON.stringify({
        module_id: l.module_id,
        title_en: l.title_en,
        title_kh: l.title_kh,
        type: l.type,
        video_url_or_key: l.video_url_or_key,
        duration_secs: l.duration_secs,
        content_en: l.content_en,
        content_kh: l.content_kh,
        attachment_url: l.attachment_url,
        is_free_preview: !l.is_free_preview,
        is_required: l.is_required,
        sort_order: l.sort_order,
      }),
    });
    await load();
  };

  const saveLessonEdit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editLesson) return;
    await apiFetch(`/api/v1/lessons/${editLesson.id}`, {
      method: "PATCH",
      body: JSON.stringify({
        ...editLesson,
        duration_secs: Number(editLesson.duration_secs || 0),
      }),
    });
    setEditLesson(null);
    setMsg("Lesson updated!");
    await load();
  };

  const deleteLesson = async (lessonId: string) => {
    await apiFetch(`/api/v1/lessons/${lessonId}`, { method: "DELETE" });
    setMsg("Lesson deleted.");
    await load();
  };

  const uploadMedia = async (file: File) => {
    const fd = new FormData();
    const isPdf = file.type.includes("pdf") || file.name.toLowerCase().endsWith(".pdf");
    fd.append("file", file);
    fd.append("asset_type", isPdf ? "pdf" : "video");
    fd.append("course_id", id);
    try {
      const res = await apiFetch("/api/v1/media/assets/upload", { method: "POST", body: fd });
      setUploadedAsset({ ...res, isPdf });
      setMsg(`Uploaded ${res.object_key}`);
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const triggerTranscode = async (assetId: string) => {
    const res = await apiFetch(`/api/v1/media/assets/${assetId}/transcode`, { method: "POST" });
    setMsg(`HLS transcode job queued: ${res.doc_no} (${res.status})`);
  };

  const act = async (action: "publish" | "archive" | "unpublish") => {
    try {
      await apiFetch(`/api/v1/courses/${id}/${action}`, { method: "POST" });
      setMsg(`Course ${action}ed!`);
      await load();
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  if (!course) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <Link href="/courses" className="inline-flex items-center gap-1.5 text-sm text-fg-muted hover:text-primary">
        <ArrowLeft className="w-4 h-4" /> Back to Courses
      </Link>
      <PageHeader
        title={course.title_en}
        subtitle={course.title_kh}
        action={
          <div className="flex flex-wrap items-center gap-2">
            <Badge tone={course.status === "published" ? "success" : "warning"}>{course.status}</Badge>
            <button type="button" onClick={openEditCourse} className="h-9 px-3 rounded-xl border border-border bg-card hover:bg-muted text-xs font-semibold inline-flex items-center gap-1">
              <Pencil className="w-3.5 h-3.5" /> Edit Details
            </button>
            <button type="button" onClick={() => act("publish")} className="h-9 px-4 rounded-xl bg-success text-white text-xs font-semibold khmer-safe">{t("Publish")}</button>
            <button type="button" onClick={() => act("archive")} className="h-9 px-4 rounded-xl border border-border bg-card hover:bg-muted text-xs font-semibold khmer-safe">{t("Archive")}</button>
          </div>
        }
      />
      {msg && <div className="rounded-xl border border-info/30 bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2 space-y-4">
          {(course.modules || []).map((m: any, mi: number) => (
            <Section
              key={m.id}
              title={m.title_en}
              description={m.title_kh}
              actions={
                <div className="flex items-center gap-1">
                  <button type="button" onClick={() => moveModule(mi, -1)} disabled={mi === 0} className="h-7 w-7 rounded-lg border border-border hover:bg-muted flex items-center justify-center disabled:opacity-40" aria-label="Move module up"><ArrowUp className="w-3.5 h-3.5" /></button>
                  <button type="button" onClick={() => moveModule(mi, 1)} disabled={mi === course.modules.length - 1} className="h-7 w-7 rounded-lg border border-border hover:bg-muted flex items-center justify-center disabled:opacity-40" aria-label="Move module down"><ArrowDown className="w-3.5 h-3.5" /></button>
                </div>
              }
              flush
            >
              <div className="divide-y divide-border">
                {(m.lessons || []).map((l: any, li: number) => (
                  <div key={l.id} className="px-4 py-3 flex items-center justify-between gap-3 text-sm">
                    <div className="flex items-center gap-2.5 min-w-0">
                      {l.type === "video" ? <Play className="w-4 h-4 text-primary shrink-0" /> : l.type === "quiz" ? <HelpCircle className="w-4 h-4 text-warning shrink-0" /> : l.type === "download" ? <Download className="w-4 h-4 text-success shrink-0" /> : <FileText className="w-4 h-4 text-fg-muted shrink-0" />}
                      <div className="min-w-0">
                        <div className="font-medium truncate">{l.title_en}</div>
                        <div className="text-xs text-fg-muted khmer-safe truncate">{l.title_kh}</div>
                      </div>
                    </div>
                    <div className="flex items-center gap-1.5 shrink-0">
                      {l.type !== "quiz" && (
                        <button
                          type="button"
                          onClick={() => toggleLessonPreview(l)}
                          className={`px-2 py-0.5 rounded-full text-[11px] font-semibold border transition ${l.is_free_preview ? "border-success/30 bg-success-soft text-success" : "border-border bg-muted text-fg-muted"}`}
                        >
                          {l.is_free_preview ? "Preview ON" : "Preview OFF"}
                        </button>
                      )}
                      {l.quiz_id && <Link href="/quizzes" className="text-xs text-primary underline mr-1">Quiz</Link>}
                      <button type="button" onClick={() => moveLesson(m, li, -1)} disabled={li === 0} className="p-1 rounded hover:bg-muted disabled:opacity-30" aria-label="Up"><ArrowUp className="w-3.5 h-3.5" /></button>
                      <button type="button" onClick={() => moveLesson(m, li, 1)} disabled={li === m.lessons.length - 1} className="p-1 rounded hover:bg-muted disabled:opacity-30" aria-label="Down"><ArrowDown className="w-3.5 h-3.5" /></button>
                      <button type="button" onClick={() => setEditLesson({ ...l })} className="p-1 rounded hover:bg-muted text-fg-muted hover:text-primary" aria-label="Edit lesson"><Pencil className="w-3.5 h-3.5" /></button>
                      <button type="button" onClick={() => deleteLesson(l.id)} className="p-1 rounded hover:bg-danger-soft text-danger" aria-label="Delete lesson"><Trash2 className="w-3.5 h-3.5" /></button>
                    </div>
                  </div>
                ))}
              </div>
            </Section>
          ))}
        </div>

        <div className="space-y-4">
          <Section title={t("Add Module")}>
            <div className="space-y-2.5">
              <input value={modEn} onChange={(e) => setModEn(e.target.value)} placeholder={t("Module Title (EN)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
              <input value={modKh} onChange={(e) => setModKh(e.target.value)} placeholder={t("Module Title (KH)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
              <button type="button" onClick={addModule} className="w-full h-9 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center justify-center gap-1"><Plus className="w-3.5 h-3.5" /> {t("Add Module")}</button>
            </div>
          </Section>

          <Section title={t("Add Lesson")}>
            <div className="space-y-2.5">
              <Select value={lesForm.module_id} onChange={(v) => setLesForm({ ...lesForm, module_id: v })} options={(course.modules || []).map((m: any) => ({ value: m.id, label: m.title_en }))} />
              <input value={lesForm.title_en} onChange={(e) => setLesForm({ ...lesForm, title_en: e.target.value })} placeholder={t("Lesson Title (EN)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
              <input value={lesForm.title_kh} onChange={(e) => setLesForm({ ...lesForm, title_kh: e.target.value })} placeholder={t("Lesson Title (KH)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
              <div className="flex gap-2">
                <Select value={lesForm.type} onChange={(v) => setLesForm({ ...lesForm, type: v })} options={[{ value: "video", label: "Video" }, { value: "article", label: "Article" }, { value: "quiz", label: "Quiz" }, { value: "download", label: "Download" }]} />
                <input type="number" value={lesForm.duration_secs} onChange={(e) => setLesForm({ ...lesForm, duration_secs: e.target.value })} placeholder={t("Secs")} className="h-9 px-2.5 rounded-lg border border-border bg-bg text-sm w-24" />
              </div>
              <button type="button" onClick={() => setLesForm({ ...lesForm, is_free_preview: !lesForm.is_free_preview })} className={`w-full h-8 rounded-lg border text-xs font-semibold ${lesForm.is_free_preview ? "border-success/30 bg-success-soft text-success" : "border-border bg-muted"}`}>
                Free Preview: {lesForm.is_free_preview ? "ON" : "OFF"}
              </button>
              <button type="button" onClick={addLesson} className="w-full h-9 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">{t("Add Lesson")}</button>
            </div>
          </Section>

          <Section title={t("Upload Video / PDF to MinIO")}>
            <div className="space-y-3">
              <label className="flex flex-col items-center justify-center p-5 border-2 border-dashed border-border rounded-xl cursor-pointer hover:bg-muted/50 text-xs text-fg-muted gap-1.5">
                <Upload className="w-5 h-5 text-primary" />
                <span>Select MP4 / PDF / Image</span>
                <input type="file" className="hidden" onChange={(e) => e.target.files?.[0] && uploadMedia(e.target.files[0])} />
              </label>
              {uploadedAsset && !uploadedAsset.isPdf && (
                <button
                  type="button"
                  onClick={() => triggerTranscode(uploadedAsset.id)}
                  className="w-full h-9 rounded-lg bg-success text-white text-xs font-semibold inline-flex items-center justify-center gap-1.5"
                >
                  <Film className="w-3.5 h-3.5" /> Transcode to HLS
                </button>
              )}
            </div>
          </Section>
        </div>
      </div>

      {/* Edit Course Details Modal */}
      <Modal open={editCourseOpen} onClose={() => setEditCourseOpen(false)} title="Edit Course Details" maxWidth="max-w-xl">
        {courseForm && (
          <form onSubmit={saveCourse} className="space-y-3">
            <div className="grid grid-cols-2 gap-2">
              <input required value={courseForm.title_en} onChange={(e) => setCourseForm({ ...courseForm, title_en: e.target.value })} placeholder={t("English Title")} className="h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
              <input required value={courseForm.title_kh} onChange={(e) => setCourseForm({ ...courseForm, title_kh: e.target.value })} placeholder={t("Khmer Title")} className="h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
            </div>
            <textarea rows={2} value={courseForm.summary_en} onChange={(e) => setCourseForm({ ...courseForm, summary_en: e.target.value })} placeholder={t("Summary (EN)")} className="w-full p-2.5 rounded-lg border border-border bg-bg text-xs" />
            <textarea rows={2} value={courseForm.summary_kh} onChange={(e) => setCourseForm({ ...courseForm, summary_kh: e.target.value })} placeholder={t("Summary (KH)")} className="w-full p-2.5 rounded-lg border border-border bg-bg text-xs khmer-safe" />
            <div className="flex gap-2">
              <Select value={courseForm.category_id} onChange={(v) => setCourseForm({ ...courseForm, category_id: v })} options={cats.map((ct) => ({ value: ct.id, label: ct.name_en }))} />
              <Select value={courseForm.level} onChange={(v) => setCourseForm({ ...courseForm, level: v })} options={[{ value: "beginner", label: "Beginner" }, { value: "intermediate", label: "Intermediate" }, { value: "advanced", label: "Advanced" }]} />
            </div>
            <div className="flex flex-wrap items-center gap-2">
              <button type="button" onClick={() => setCourseForm({ ...courseForm, is_free: !courseForm.is_free, price_usd: "0" })} className={`h-9 px-3 rounded-lg border text-xs font-semibold ${courseForm.is_free ? "border-success/30 bg-success-soft text-success" : "border-border bg-muted"}`}>
                {courseForm.is_free ? "Free" : "Paid"}
              </button>
              {!courseForm.is_free && <input type="number" step="0.01" value={courseForm.price_usd} onChange={(e) => setCourseForm({ ...courseForm, price_usd: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-bg text-sm w-28" />}
              <button type="button" onClick={() => setCourseForm({ ...courseForm, certificate_enabled: !courseForm.certificate_enabled })} className={`h-9 px-3 rounded-lg border text-xs font-semibold ${courseForm.certificate_enabled ? "border-info/30 bg-info-soft text-info" : "border-border bg-muted"}`}>
                Certificate: {courseForm.certificate_enabled ? "ON" : "OFF"}
              </button>
            </div>
            <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
          </form>
        )}
      </Modal>

      {/* Edit Lesson Modal */}
      <Modal open={!!editLesson} onClose={() => setEditLesson(null)} title="Edit Lesson">
        {editLesson && (
          <form onSubmit={saveLessonEdit} className="space-y-3">
            <input required value={editLesson.title_en} onChange={(e) => setEditLesson({ ...editLesson, title_en: e.target.value })} placeholder={t("Lesson Title (EN)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
            <input required value={editLesson.title_kh} onChange={(e) => setEditLesson({ ...editLesson, title_kh: e.target.value })} placeholder={t("Lesson Title (KH)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
            <input type="number" value={editLesson.duration_secs} onChange={(e) => setEditLesson({ ...editLesson, duration_secs: e.target.value })} placeholder={t("Secs")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
            <input value={editLesson.video_url_or_key || ""} onChange={(e) => setEditLesson({ ...editLesson, video_url_or_key: e.target.value })} placeholder={t("HLS key (e.g. hls/sample/master.m3u8)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-xs font-mono" />
            <textarea rows={3} value={editLesson.content_en || ""} onChange={(e) => setEditLesson({ ...editLesson, content_en: e.target.value })} placeholder={t("Notes (EN)")} className="w-full p-2.5 rounded-lg border border-border bg-bg text-xs" />
            <textarea rows={3} value={editLesson.content_kh || ""} onChange={(e) => setEditLesson({ ...editLesson, content_kh: e.target.value })} placeholder={t("Notes (KH)")} className="w-full p-2.5 rounded-lg border border-border bg-bg text-xs khmer-safe" />
            <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
          </form>
        )}
      </Modal>
    </div>
  );
}
