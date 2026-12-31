"use client";
import { useEffect, useState } from "react";
import { HelpCircle, Plus, Trash2 } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

const EMPTY_OPTS = [
  { en: "", kh: "" },
  { en: "", kh: "" },
  { en: "", kh: "" },
  { en: "", kh: "" },
];

export default function QuizzesPage() {
  const { t } = useAdminAuth();
  const [tab, setTab] = useState<"editor" | "attempts">("editor");
  const [quizzes, setQuizzes] = useState<any[] | null>(null);
  const [attempts, setAttempts] = useState<any[]>([]);
  const [active, setActive] = useState<any>(null);
  const [cfg, setCfg] = useState({ passing_score_pct: "80", time_limit_mins: "15", max_attempts: "3", is_required_for_cert: true });
  const [qEn, setQEn] = useState("");
  const [qKh, setQKh] = useState("");
  const [opts, setOpts] = useState(EMPTY_OPTS);
  const [expEn, setExpEn] = useState("");
  const [expKh, setExpKh] = useState("");
  const [correct, setCorrect] = useState(0);
  const [msg, setMsg] = useState("");

  const selectQuiz = async (id: string) => {
    const q = await apiFetch(`/api/v1/quizzes/${id}`);
    setActive(q);
    setCfg({
      passing_score_pct: String(Number(q.passing_score_pct || 80)),
      time_limit_mins: String(q.time_limit_mins ?? 15),
      max_attempts: String(q.max_attempts ?? 3),
      is_required_for_cert: q.is_required_for_cert !== false,
    });
  };

  const loadList = () =>
    Promise.all([
      apiFetch("/api/v1/quizzes"),
      apiFetch("/api/v1/quizzes/attempts").catch(() => []),
    ]).then(([qs, ats]) => {
      setQuizzes(qs);
      setAttempts(ats || []);
      if (qs[0] && !active) selectQuiz(qs[0].id);
    });

  useEffect(() => { loadList(); }, []);

  const saveConfig = async () => {
    if (!active) return;
    await apiFetch(`/api/v1/quizzes/${active.id}`, {
      method: "PATCH",
      body: JSON.stringify({
        passing_score_pct: Number(cfg.passing_score_pct),
        time_limit_mins: Number(cfg.time_limit_mins),
        max_attempts: Number(cfg.max_attempts),
        is_required_for_cert: cfg.is_required_for_cert,
      }),
    });
    setMsg("Quiz settings saved!");
    await loadList();
    await selectQuiz(active.id);
  };

  const addQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!active) return;
    const validOpts = opts
      .map((o) => ({ en: o.en.trim(), kh: o.kh.trim() || o.en.trim() }))
      .filter((o) => o.en.length > 0);
    if (validOpts.length < 2) {
      setMsg("Please enter at least 2 options.");
      return;
    }
    const corrIdx = Math.min(correct, validOpts.length - 1);
    await apiFetch("/api/v1/quizzes/questions", {
      method: "POST",
      body: JSON.stringify({
        quiz_id: active.id,
        question_en: qEn,
        question_kh: qKh,
        options_json: validOpts,
        correct_option_index: corrIdx,
        explanation_en: expEn,
        explanation_kh: expKh,
        sort_order: active.questions?.length || 0,
      }),
    });
    setQEn(""); setQKh(""); setOpts(EMPTY_OPTS); setExpEn(""); setExpKh(""); setCorrect(0);
    setMsg("Question added!");
    await selectQuiz(active.id);
    await loadList();
  };

  const delQ = async (qid: string) => {
    await apiFetch(`/api/v1/quizzes/questions/${qid}`, { method: "DELETE" });
    if (active) await selectQuiz(active.id);
    await loadList();
  };

  if (!quizzes) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader icon={<HelpCircle className="w-5 h-5" />} title={t("Quiz Editor")} subtitle="Author bilingual EN/KH multiple-choice assessments & review student attempts" />
      {msg && <div className="rounded-xl bg-success-soft text-success px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="flex gap-1 bg-muted p-1 rounded-xl w-fit">
        <button type="button" onClick={() => setTab("editor")} className={`px-4 py-1.5 rounded-lg text-xs font-semibold ${tab === "editor" ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
          Editor ({quizzes.length})
        </button>
        <button type="button" onClick={() => setTab("attempts")} className={`px-4 py-1.5 rounded-lg text-xs font-semibold khmer-safe ${tab === "attempts" ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
          {t("Student Attempts")} ({attempts.length})
        </button>
      </div>

      {tab === "editor" ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="space-y-2">
            {quizzes.map((q) => (
              <button
                key={q.id}
                type="button"
                onClick={() => selectQuiz(q.id)}
                className={`w-full text-left p-4 rounded-2xl border transition ${active?.id === q.id ? "border-primary bg-accent/40" : "border-border bg-card hover:bg-muted"}`}
              >
                <div className="font-semibold text-sm">{q.lesson_title_en}</div>
                <div className="text-xs text-fg-muted khmer-safe">{q.lesson_title_kh}</div>
                <div className="flex gap-2 mt-2">
                  <Badge tone="info">Pass {q.passing_score_pct}%</Badge>
                  <Badge tone="neutral">{q.question_count} Qs</Badge>
                </div>
              </button>
            ))}
          </div>

          <div className="lg:col-span-2 space-y-4">
            {active && (
              <>
                <Section title={t("Quiz Settings")}>
                  <div className="flex flex-wrap items-end gap-3 text-xs">
                    <label className="space-y-1">
                      <span className="text-fg-muted">Pass %</span>
                      <input type="number" value={cfg.passing_score_pct} onChange={(e) => setCfg({ ...cfg, passing_score_pct: e.target.value })} className="block w-24 h-9 px-2.5 rounded-lg border border-border bg-bg text-sm tabular-nums" />
                    </label>
                    <label className="space-y-1">
                      <span className="text-fg-muted">Time Limit (m)</span>
                      <input type="number" value={cfg.time_limit_mins} onChange={(e) => setCfg({ ...cfg, time_limit_mins: e.target.value })} className="block w-24 h-9 px-2.5 rounded-lg border border-border bg-bg text-sm tabular-nums" />
                    </label>
                    <label className="space-y-1">
                      <span className="text-fg-muted">Max Attempts</span>
                      <input type="number" value={cfg.max_attempts} onChange={(e) => setCfg({ ...cfg, max_attempts: e.target.value })} className="block w-24 h-9 px-2.5 rounded-lg border border-border bg-bg text-sm tabular-nums" />
                    </label>
                    <button type="button" onClick={() => setCfg({ ...cfg, is_required_for_cert: !cfg.is_required_for_cert })} className={`h-9 px-3 rounded-lg border font-semibold ${cfg.is_required_for_cert ? "border-success/30 bg-success-soft text-success" : "border-border bg-muted"}`}>
                      Required for Cert: {cfg.is_required_for_cert ? "YES" : "NO"}
                    </button>
                    <button type="button" onClick={saveConfig} className="h-9 px-4 rounded-lg bg-primary text-primary-fg font-semibold khmer-safe">{t("Save")}</button>
                  </div>
                </Section>

                <Section title={`Questions (${active.questions?.length || 0})`}>
                  <div className="space-y-3">
                    {(active.questions || []).map((q: any, i: number) => (
                      <div key={q.id} className="rounded-xl border border-border p-4 flex justify-between gap-3">
                        <div className="space-y-1 text-sm">
                          <div className="font-semibold">{i + 1}. {q.question_en}</div>
                          <div className="text-xs text-fg-muted khmer-safe">{q.question_kh}</div>
                          <div className="flex flex-wrap gap-1.5 pt-1">
                            {(q.options_json || []).map((o: any, oi: number) => (
                              <span key={oi} className={`px-2 py-0.5 rounded-md text-xs border ${oi === q.correct_option_index ? "border-success/40 bg-success-soft text-success font-semibold" : "border-border bg-muted text-fg-muted"}`}>
                                {String.fromCharCode(65 + oi)}: {o.en}
                              </span>
                            ))}
                          </div>
                        </div>
                        <button type="button" onClick={() => delQ(q.id)} className="p-2 rounded-lg text-danger hover:bg-danger-soft self-start"><Trash2 className="w-4 h-4" /></button>
                      </div>
                    ))}
                  </div>
                </Section>

                <Section title={t("Add Question")}>
                  <form onSubmit={addQuestion} className="space-y-3">
                    <input required placeholder={t("Question (English)")} value={qEn} onChange={(e) => setQEn(e.target.value)} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
                    <input required placeholder={t("Question (Khmer)")} value={qKh} onChange={(e) => setQKh(e.target.value)} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
                    <div className="space-y-2">
                      {opts.map((o, idx) => (
                        <div key={idx} className="grid grid-cols-1 sm:grid-cols-12 gap-2 items-center">
                          <button
                            type="button"
                            onClick={() => setCorrect(idx)}
                            className={`sm:col-span-2 h-9 px-2 rounded-lg border text-xs font-semibold ${correct === idx ? "border-success/40 bg-success-soft text-success" : "border-border bg-muted text-fg-muted"}`}
                          >
                            {correct === idx ? "✓ " : ""}Opt {String.fromCharCode(65 + idx)}
                          </button>
                          <input
                            required={idx < 2}
                            placeholder={`Option ${String.fromCharCode(65 + idx)} (EN)`}
                            value={o.en}
                            onChange={(e) => setOpts((prev) => prev.map((it, i) => (i === idx ? { ...it, en: e.target.value } : it)))}
                            className="sm:col-span-5 h-9 px-3 rounded-lg border border-border bg-bg text-xs"
                          />
                          <input
                            placeholder={`Option ${String.fromCharCode(65 + idx)} (KH)`}
                            value={o.kh}
                            onChange={(e) => setOpts((prev) => prev.map((it, i) => (i === idx ? { ...it, kh: e.target.value } : it)))}
                            className="sm:col-span-5 h-9 px-3 rounded-lg border border-border bg-bg text-xs khmer-safe"
                          />
                        </div>
                      ))}
                    </div>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                      <input placeholder={t("Explanation (EN)")} value={expEn} onChange={(e) => setExpEn(e.target.value)} className="h-9 px-3 rounded-lg border border-border bg-bg text-xs" />
                      <input placeholder={t("Explanation (KH)")} value={expKh} onChange={(e) => setExpKh(e.target.value)} className="h-9 px-3 rounded-lg border border-border bg-bg text-xs khmer-safe" />
                    </div>
                    <button type="submit" className="h-9 px-5 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe"><Plus className="w-3.5 h-3.5" /> {t("Add Question")}</button>
                  </form>
                </Section>
              </>
            )}
          </div>
        </div>
      ) : (
        <Section title={t("Student Attempts")} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Student")}</th>
                  <th className="p-3 khmer-safe">{t("Quiz Lesson")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Attempt")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Score")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 khmer-safe">{t("Time")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {attempts.map((a) => (
                  <tr key={a.id}>
                    <td className="p-3 font-medium">{a.student_name}</td>
                    <td className="p-3 text-xs">{a.lesson_title}</td>
                    <td className="p-3 text-right">#{a.attempt_no}</td>
                    <td className="p-3 text-right font-semibold">{a.score_pct}% ({a.correct_count}/{a.total_questions})</td>
                    <td className="p-3"><Badge tone={a.passed ? "success" : "danger"}>{a.passed ? "Passed" : "Failed"}</Badge></td>
                    <td className="p-3 text-xs text-fg-muted">{a.attempted_at ? String(a.attempted_at).slice(0, 16).replace("T", " ") : "—"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}
    </div>
  );
}
