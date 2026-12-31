"use client";
import { useEffect, useState } from "react";
import { Users, Plus, Flame } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, Modal, PageHeader, Section, Select } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function StudentsPage() {
  const { t } = useAdminAuth();
  const [tab, setTab] = useState<"enrollments" | "cohorts">("enrollments");
  const [enrs, setEnrs] = useState<any[] | null>(null);
  const [cohorts, setCohorts] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [courses, setCourses] = useState<any[]>([]);
  const [open, setOpen] = useState(false);
  const [cohortOpen, setCohortOpen] = useState(false);
  const [selUser, setSelUser] = useState("");
  const [selCourse, setSelCourse] = useState("");
  const [chForm, setChForm] = useState({ course_id: "", name: "", start_date: "", end_date: "" });
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/enrollments"),
      apiFetch("/api/v1/users"),
      apiFetch("/api/v1/courses"),
      apiFetch("/api/v1/cohorts").catch(() => []),
    ]).then(([e, u, c, ch]) => {
      setEnrs(e);
      setUsers(u.filter((x: any) => x.role === "student"));
      setCourses(c);
      setCohorts(ch || []);
      if (u[0] && !selUser) setSelUser(u.find((x: any) => x.role === "student")?.id || "");
      if (c[0] && !selCourse) setSelCourse(c[0].id);
      if (c[0] && !chForm.course_id) setChForm((f) => ({ ...f, course_id: c[0].id }));
    });

  useEffect(() => { load(); }, []);

  const enroll = async () => {
    try {
      await apiFetch("/api/v1/enrollments/enroll", { method: "POST", body: JSON.stringify({ user_id: selUser, course_id: selCourse, note: "Admin console manual grant" }) });
      setOpen(false); setMsg("Student enrolled!"); await load();
    } catch (e: any) { setMsg(e.message); }
  };

  const createCohort = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/v1/cohorts", {
        method: "POST",
        body: JSON.stringify({
          course_id: chForm.course_id,
          name: chForm.name.trim(),
          start_date: chForm.start_date || null,
          end_date: chForm.end_date || null,
        }),
      });
      setCohortOpen(false);
      setChForm((f) => ({ ...f, name: "", start_date: "", end_date: "" }));
      setMsg("Cohort created!");
      await load();
    } catch (e: any) { setMsg(e.message); }
  };

  const revoke = async (id: string) => {
    await apiFetch(`/api/v1/enrollments/${id}/revoke`, { method: "POST", body: JSON.stringify({ reason: "Admin revoked" }) });
    setMsg("Enrollment revoked."); await load();
  };

  if (!enrs) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<Users className="w-5 h-5" />}
        title={t("Students & Enrollments")}
        subtitle="Manage learner enrollments, cohorts, manual grants & daily study streaks"
        action={
          tab === "cohorts" ? (
            <button type="button" onClick={() => setCohortOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe">
              <Plus className="w-4 h-4" /> {t("New Cohort")}
            </button>
          ) : (
            <button type="button" onClick={() => setOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe">
              <Plus className="w-4 h-4" /> {t("Manual Enroll")}
            </button>
          )
        }
      />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="flex gap-1 bg-muted p-1 rounded-xl w-fit">
        <button type="button" onClick={() => setTab("enrollments")} className={`px-4 py-1.5 rounded-lg text-xs font-semibold ${tab === "enrollments" ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
          Enrollments ({enrs.length})
        </button>
        <button type="button" onClick={() => setTab("cohorts")} className={`px-4 py-1.5 rounded-lg text-xs font-semibold khmer-safe ${tab === "cohorts" ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
          {t("Cohorts")} ({cohorts.length})
        </button>
      </div>

      {tab === "enrollments" ? (
        <Section title={`Enrollments (${enrs.length})`} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Student")}</th>
                  <th className="p-3 khmer-safe">{t("Course")}</th>
                  <th className="p-3 khmer-safe">{t("Source")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Progress")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Streak")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {enrs.map((e) => (
                  <tr key={e.id}>
                    <td className="p-3"><div className="font-semibold">{e.student_name}</div><div className="text-xs text-fg-muted">{e.student_email}</div></td>
                    <td className="p-3 text-xs">{e.course_title}</td>
                    <td className="p-3 text-xs uppercase">{e.source}</td>
                    <td className="p-3 text-right font-semibold">{e.progress_pct}%</td>
                    <td className="p-3 text-right text-warning"><span className="inline-flex items-center gap-1"><Flame className="w-3.5 h-3.5" />{e.streak_days}d</span></td>
                    <td className="p-3"><Badge tone={e.status === "completed" ? "success" : e.status === "active" ? "info" : "danger"}>{e.status}</Badge></td>
                    <td className="p-3 text-right">
                      {e.status !== "revoked" && (
                        <button type="button" onClick={() => revoke(e.id)} className="h-7 px-2.5 rounded-lg border border-danger/30 text-danger text-xs font-semibold hover:bg-danger-soft khmer-safe">{t("Revoke")}</button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      ) : (
        <Section title={t("Cohorts")} flush>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                <th className="p-3 khmer-safe">{t("Cohort")}</th>
                <th className="p-3 khmer-safe">{t("Course")}</th>
                <th className="p-3 khmer-safe">{t("Dates")}</th>
                <th className="p-3 text-right khmer-safe">{t("Members")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {cohorts.length === 0 ? (
                <tr><td colSpan={4} className="p-6 text-center text-xs text-fg-muted">No cohorts yet.</td></tr>
              ) : cohorts.map((ch) => (
                <tr key={ch.id}>
                  <td className="p-3 font-semibold">{ch.name}</td>
                  <td className="p-3 text-xs">{ch.course_title}</td>
                  <td className="p-3 text-xs text-fg-muted">{ch.start_date || "—"} → {ch.end_date || "—"}</td>
                  <td className="p-3 text-right font-semibold">{ch.member_count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title={t("Manual Enroll")}>
        <div className="space-y-3">
          <div className="flex flex-col gap-2">
            <Select value={selUser} onChange={setSelUser} options={users.map((u) => ({ value: u.id, label: `${u.full_name} (${u.email})` }))} />
            <Select value={selCourse} onChange={setSelCourse} options={courses.map((c) => ({ value: c.id, label: c.title_en }))} />
          </div>
          <button type="button" onClick={enroll} className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </div>
      </Modal>

      <Modal open={cohortOpen} onClose={() => setCohortOpen(false)} title={t("New Cohort")}>
        <form onSubmit={createCohort} className="space-y-3">
          <Select value={chForm.course_id} onChange={(v) => setChForm({ ...chForm, course_id: v })} options={courses.map((c) => ({ value: c.id, label: c.title_en }))} />
          <input required placeholder={t("Cohort 2026 Q1")} value={chForm.name} onChange={(e) => setChForm({ ...chForm, name: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <div className="grid grid-cols-2 gap-2">
            <input type="date" value={chForm.start_date} onChange={(e) => setChForm({ ...chForm, start_date: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-bg text-xs" />
            <input type="date" value={chForm.end_date} onChange={(e) => setChForm({ ...chForm, end_date: e.target.value })} className="h-9 px-3 rounded-lg border border-border bg-bg text-xs" />
          </div>
          <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </form>
      </Modal>
    </div>
  );
}
