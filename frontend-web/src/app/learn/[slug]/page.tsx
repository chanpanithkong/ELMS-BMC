"use client";
import { useEffect, useRef, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import {
  Play, CheckCircle2, FileText, Download, HelpCircle, Award, ArrowLeft, Flame,
  Bookmark, MessageSquare, Send,
} from "lucide-react";
import { apiFetch, downloadFile } from "@/lib/api";
import { bi } from "@/lib/i18n";
import { useWebAuth } from "@/components/auth-provider";
import { HlsPlayer } from "@/components/hls-player";
import { Badge } from "@/components/ui";
import { PageSkeleton } from "@/components/skeletons";

function makeSessionId(): string {
  if (typeof crypto !== "undefined" && crypto.randomUUID) return crypto.randomUUID();
  return "00000000-0000-4000-8000-000000000000";
}

export default function LearningPlayerPage() {
  const { slug } = useParams<{ slug: string }>();
  const { locale, t, refreshMe } = useWebAuth();
  const [course, setCourse] = useState<any>(null);
  const [activeLesson, setActiveLesson] = useState<any>(null);
  const [playback, setPlayback] = useState<any>(null);
  const [tab, setTab] = useState<"notes" | "downloads" | "my_notes" | "qa">("notes");
  const [myNotes, setMyNotes] = useState<any[]>([]);
  const [noteInput, setNoteInput] = useState("");
  const [discussions, setDiscussions] = useState<any[]>([]);
  const [qaInput, setQaInput] = useState("");
  const [bookmarkedIds, setBookmarkedIds] = useState<Set<string>>(new Set());
  const [msg, setMsg] = useState("");
  const sessionIdRef = useRef<string>(makeSessionId());

  // Quiz state
  const [quizSession, setQuizSession] = useState<any>(null);
  const [quizAnswers, setQuizAnswers] = useState<Record<string, number>>({});
  const [quizResult, setQuizResult] = useState<any>(null);

  const loadCourse = async () => {
    const data = await apiFetch(`/api/v1/learning/course/${slug}`);
    setCourse(data);
    if (!activeLesson) {
      const first = data.modules?.[0]?.lessons?.[0];
      if (first) selectLesson(first);
    }
  };

  const loadBookmarks = async () => {
    try {
      const bms = await apiFetch<any[]>("/api/v1/learning/bookmarks");
      setBookmarkedIds(new Set((bms || []).map((b) => b.lesson_id)));
    } catch {
      /* ignore */
    }
  };

  useEffect(() => {
    loadCourse().catch((e) => setMsg(e.message));
    loadBookmarks();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [slug]);

  const selectLesson = async (l: any) => {
    setActiveLesson(l);
    setPlayback(null);
    setQuizSession(null);
    setQuizResult(null);
    setMsg("");
    sessionIdRef.current = makeSessionId();
    if (l.type === "video") {
      try {
        const pb = await apiFetch(`/api/v1/videos/${l.id}/playback-url`);
        setPlayback(pb);
      } catch (e: any) {
        setMsg(e.message);
      }
    }
    try {
      const [ns, ds] = await Promise.all([
        apiFetch(`/api/v1/learning/notes?lesson_id=${l.id}`),
        apiFetch(`/api/v1/learning/discussions?lesson_id=${l.id}`),
      ]);
      setMyNotes(ns || []);
      setDiscussions(ds || []);
    } catch {
      /* ignore */
    }
  };

  const handleVideoProgress = async (watchedSecs: number, ended: boolean) => {
    if (!activeLesson) return;
    try {
      await apiFetch("/api/v1/videos/telemetry", {
        method: "POST",
        body: JSON.stringify({
          lesson_id: activeLesson.id,
          session_id: sessionIdRef.current,
          position_secs: watchedSecs,
          event_type: ended ? "ended" : "heartbeat",
        }),
      });
      const res = await apiFetch("/api/v1/learning/progress", {
        method: "POST",
        body: JSON.stringify({
          lesson_id: activeLesson.id,
          watched_secs: watchedSecs,
          mark_completed: ended,
        }),
      });
      if (ended || (res.is_completed && !activeLesson.is_completed)) {
        setMsg(
          res.certificate_queued
            ? `100%! Certificate ${res.certificate_code} queued!`
            : `Saved! Progress ${res.progress_pct}% · Streak ${res.streak_days}d`,
        );
        await loadCourse();
        await refreshMe();
      }
    } catch {
      /* keep playback smooth */
    }
  };

  const handleMarkComplete = async () => {
    if (!activeLesson) return;
    try {
      const res = await apiFetch("/api/v1/learning/progress", {
        method: "POST",
        body: JSON.stringify({
          lesson_id: activeLesson.id,
          watched_secs: activeLesson.duration_secs || 600,
          mark_completed: true,
        }),
      });
      setMsg(
        res.certificate_queued
          ? `100%! Certificate ${res.certificate_code} queued!`
          : `Saved! Progress ${res.progress_pct}% · Streak ${res.streak_days}d`,
      );
      await loadCourse();
      await refreshMe();
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleToggleBookmark = async () => {
    if (!activeLesson) return;
    try {
      const res = await apiFetch<{ bookmarked: boolean }>("/api/v1/learning/bookmarks", {
        method: "POST",
        body: JSON.stringify({ lesson_id: activeLesson.id }),
      });
      setBookmarkedIds((prev) => {
        const next = new Set(prev);
        if (res.bookmarked) next.add(activeLesson.id);
        else next.delete(activeLesson.id);
        return next;
      });
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleDownloadResource = async (lessonId: string, label: string) => {
    try {
      const safe = label.toLowerCase().endsWith(".pdf") ? label : `${label.replace(/[^a-zA-Z0-9_-]/g, "_")}.pdf`;
      await downloadFile(`/api/v1/videos/${lessonId}/download`, safe);
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleDownloadCertificate = async () => {
    if (!course?.certificate_id) return;
    try {
      await downloadFile(`/api/v1/certificates/${course.certificate_id}/pdf`, `${course.certificate_code || "certificate"}.pdf`);
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleStartQuiz = async () => {
    if (!activeLesson?.quiz_id) return;
    setMsg("");
    try {
      const q = await apiFetch(`/api/v1/quizzes/${activeLesson.quiz_id}/start`, { method: "POST" });
      setQuizSession(q);
      setQuizAnswers({});
      setQuizResult(null);
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const handleSubmitQuiz = async () => {
    if (!quizSession || !activeLesson?.quiz_id) return;
    try {
      const res = await apiFetch(`/api/v1/quizzes/${activeLesson.quiz_id}/submit`, {
        method: "POST",
        body: JSON.stringify({ attempt_id: quizSession.attempt_id, answers: quizAnswers }),
      });
      setQuizResult(res);
      await loadCourse();
      await refreshMe();
    } catch (e: any) {
      setMsg(e.message);
    }
  };

  const saveNote = async () => {
    if (!noteInput.trim() || !activeLesson) return;
    await apiFetch("/api/v1/learning/notes", {
      method: "POST",
      body: JSON.stringify({ lesson_id: activeLesson.id, body: noteInput.trim() }),
    });
    setNoteInput("");
    const ns = await apiFetch(`/api/v1/learning/notes?lesson_id=${activeLesson.id}`);
    setMyNotes(ns || []);
  };

  const postDiscussion = async () => {
    if (!qaInput.trim() || !activeLesson) return;
    await apiFetch("/api/v1/learning/discussions", {
      method: "POST",
      body: JSON.stringify({ lesson_id: activeLesson.id, body: qaInput.trim() }),
    });
    setQaInput("");
    const ds = await apiFetch(`/api/v1/learning/discussions?lesson_id=${activeLesson.id}`);
    setDiscussions(ds || []);
  };

  if (!course) return msg ? <div className="p-8 text-center text-danger">{msg}</div> : <PageSkeleton />;

  const pct = Number(course.progress_pct || 0);
  const isBookmarked = activeLesson ? bookmarkedIds.has(activeLesson.id) : false;

  return (
    <div className="max-w-7xl mx-auto px-4 py-6 space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link href="/my-learning" className="inline-flex items-center gap-1.5 text-sm text-fg-muted hover:text-primary khmer-safe">
          <ArrowLeft className="w-4 h-4" /> {t("My Learning")}
        </Link>
        <div className="flex items-center gap-2.5">
          {activeLesson && (
            <button
              type="button"
              onClick={handleToggleBookmark}
              className={`h-9 px-3 rounded-lg border text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe transition ${
                isBookmarked ? "border-warning/40 bg-warning-soft text-warning" : "border-border bg-card hover:bg-muted text-fg-muted"
              }`}
            >
              <Bookmark className={`w-3.5 h-3.5 ${isBookmarked ? "fill-current" : ""}`} />
              {isBookmarked ? t("Bookmarked") : t("Bookmark")}
            </button>
          )}
          {course.certificate_id && (
            <button
              type="button"
              onClick={handleDownloadCertificate}
              className="h-9 px-4 rounded-lg bg-success text-white text-xs font-semibold inline-flex items-center gap-1.5 hover:opacity-90 khmer-safe"
            >
              <Award className="w-4 h-4" /> {t("Download Certificate")}
            </button>
          )}
          <Badge tone={pct >= 100 ? "success" : "info"} dot>{pct.toFixed(0)}%</Badge>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
        {/* Main Player Area */}
        <div className="lg:col-span-2 space-y-4">
          {activeLesson?.type === "video" && (
            <div className="space-y-3">
              {playback ? (
                <HlsPlayer
                  src={playback.hls_url}
                  title={bi(activeLesson.title_en, activeLesson.title_kh, locale)}
                  provider={playback.provider}
                  expiresInSecs={playback.expires_in_secs}
                  resumeSecs={playback.resume_secs || 0}
                  onProgress={handleVideoProgress}
                />
              ) : (
                <div className="aspect-video rounded-2xl bg-slate-950 text-white flex flex-col items-center justify-center p-6 text-center space-y-3 border border-border">
                  <Play className="w-10 h-10 text-sky-400" />
                  <div className="text-xs text-slate-400 khmer-safe">{t("Loading...")}</div>
                </div>
              )}
              <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-border bg-card px-4 py-3">
                <div className="font-bold text-sm khmer-safe">{bi(activeLesson.title_en, activeLesson.title_kh, locale)}</div>
                <button
                  type="button"
                  onClick={handleMarkComplete}
                  className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 hover:opacity-90 khmer-safe"
                >
                  <CheckCircle2 className="w-4 h-4" /> {t("Mark Complete")}
                </button>
              </div>
            </div>
          )}

          {activeLesson?.type === "article" && (
            <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
              <h2 className="text-xl font-bold khmer-safe">{bi(activeLesson.title_en, activeLesson.title_kh, locale)}</h2>
              <p className="text-sm leading-relaxed text-fg-muted whitespace-pre-wrap khmer-safe">
                {bi(activeLesson.content_en, activeLesson.content_kh, locale)}
              </p>
              <button type="button" onClick={handleMarkComplete} className="h-10 px-5 rounded-xl bg-primary text-primary-fg text-sm font-semibold khmer-safe">
                {t("Mark Complete")}
              </button>
            </div>
          )}

          {activeLesson?.type === "download" && (
            <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
              <h2 className="text-xl font-bold flex items-center gap-2 khmer-safe">
                <Download className="w-5 h-5 text-primary" /> {bi(activeLesson.title_en, activeLesson.title_kh, locale)}
              </h2>
              <p className="text-sm text-fg-muted">
                Worksheet: <code className="text-xs bg-muted px-2 py-0.5 rounded">{activeLesson.attachment_url || "elms_architecture.pdf"}</code>
              </p>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  onClick={() => handleDownloadResource(activeLesson.id, activeLesson.attachment_url?.split("/").pop() || "worksheet.pdf")}
                  className="h-10 px-5 rounded-xl bg-primary text-primary-fg text-sm font-semibold inline-flex items-center gap-2 khmer-safe"
                >
                  <Download className="w-4 h-4" /> {t("Download File")}
                </button>
                <button type="button" onClick={handleMarkComplete} className="h-10 px-5 rounded-xl border border-border bg-card hover:bg-muted text-sm font-semibold khmer-safe">
                  {t("Mark Complete")}
                </button>
              </div>
            </div>
          )}

          {activeLesson?.type === "quiz" && (
            <div className="rounded-2xl border border-border bg-card p-6 space-y-4">
              <div className="flex items-center justify-between">
                <h2 className="text-xl font-bold flex items-center gap-2 khmer-safe">
                  <HelpCircle className="w-5 h-5 text-primary" /> {bi(activeLesson.title_en, activeLesson.title_kh, locale)}
                </h2>
                {!quizSession && (
                  <button type="button" onClick={handleStartQuiz} className="h-10 px-5 rounded-xl bg-primary text-primary-fg text-sm font-semibold khmer-safe">
                    {t("Start Quiz")}
                  </button>
                )}
              </div>

              {quizSession && !quizResult && (
                <div className="space-y-5">
                  <div className="text-xs text-fg-muted tabular-nums">
                    Attempt {quizSession.attempt_no} / {quizSession.max_attempts} · Pass: {quizSession.passing_score_pct}%
                  </div>
                  {(quizSession.questions || []).map((q: any, idx: number) => (
                    <div key={q.id} className="rounded-xl border border-border p-4 space-y-2.5">
                      <div className="font-semibold text-sm khmer-safe">{idx + 1}. {bi(q.question_en, q.question_kh, locale)}</div>
                      <div className="space-y-1.5">
                        {(q.options || []).map((opt: any, oi: number) => (
                          <button
                            key={oi}
                            type="button"
                            onClick={() => setQuizAnswers((prev) => ({ ...prev, [q.id]: oi }))}
                            className={`w-full text-left px-3.5 py-2 rounded-lg border text-sm khmer-safe transition ${
                              quizAnswers[q.id] === oi ? "border-primary bg-accent text-primary font-medium" : "border-border hover:bg-muted"
                            }`}
                          >
                            {bi(opt.en, opt.kh, locale)}
                          </button>
                        ))}
                      </div>
                    </div>
                  ))}
                  <button type="button" onClick={handleSubmitQuiz} className="h-11 px-6 rounded-xl bg-success text-white text-sm font-semibold khmer-safe">
                    {t("Submit Quiz")}
                  </button>
                </div>
              )}

              {quizResult && (
                <div className={`rounded-xl border p-4 space-y-2 ${quizResult.passed ? "border-success/30 bg-success-soft text-success" : "border-danger/30 bg-danger-soft text-danger"}`}>
                  <div className="text-lg font-bold tabular-nums">
                    {quizResult.passed ? "PASSED ✓" : "NOT PASSED"} — {quizResult.score_pct}% ({quizResult.correct_count}/{quizResult.total_questions})
                  </div>
                  {quizResult.certificate_code && (
                    <div className="text-sm">Certificate ready: <strong>{quizResult.certificate_code}</strong></div>
                  )}
                </div>
              )}
            </div>
          )}

          {msg && (
            <div className="rounded-xl border border-info/30 bg-info-soft text-info px-4 py-2.5 text-sm flex items-center gap-2">
              <Flame className="w-4 h-4 shrink-0" /> {msg}
            </div>
          )}

          {/* Notes / Downloads / My Notes / Q&A Tabs */}
          <div className="rounded-2xl border border-border bg-card overflow-hidden">
            <div className="flex flex-wrap border-b border-border px-4">
              {([
                ["notes", t("Lesson Notes")],
                ["downloads", t("Downloads")],
                ["my_notes", t("My Notes")],
                ["qa", `${t("Q&A")} (${discussions.length})`],
              ] as const).map(([k, label]) => (
                <button
                  key={k}
                  type="button"
                  onClick={() => setTab(k)}
                  className={`px-4 py-3 text-sm font-medium border-b-2 transition khmer-safe whitespace-nowrap ${
                    tab === k ? "border-primary text-primary" : "border-transparent text-fg-muted hover:text-fg"
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
            <div className="p-4 text-sm text-fg-muted">
              {tab === "notes" && (
                <p className="khmer-safe">{bi(activeLesson?.content_en, activeLesson?.content_kh, locale) || "No additional lesson notes."}</p>
              )}
              {tab === "downloads" && (
                activeLesson?.attachment_url ? (
                  <button
                    type="button"
                    onClick={() => handleDownloadResource(activeLesson.id, activeLesson.attachment_url.split("/").pop() || "resource.pdf")}
                    className="inline-flex items-center gap-2 h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe"
                  >
                    <Download className="w-3.5 h-3.5" /> {activeLesson.attachment_url.split("/").pop()}
                  </button>
                ) : (
                  <div>No downloadable attachment for this lesson.</div>
                )
              )}
              {tab === "my_notes" && (
                <div className="space-y-3">
                  <div className="flex gap-2">
                    <input value={noteInput} onChange={(e) => setNoteInput(e.target.value)} placeholder={t("Write a note...")} className="flex-1 h-9 px-3 rounded-lg border border-border bg-bg text-fg text-sm khmer-safe" />
                    <button type="button" onClick={saveNote} className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">{t("Save Note")}</button>
                  </div>
                  {myNotes.map((n) => (
                    <div key={n.id} className="rounded-lg bg-muted p-3 text-fg khmer-safe">{n.body}</div>
                  ))}
                </div>
              )}
              {tab === "qa" && (
                <div className="space-y-3">
                  <div className="flex gap-2">
                    <input
                      value={qaInput}
                      onChange={(e) => setQaInput(e.target.value)}
                      placeholder={t("Ask a question about this lesson...")}
                      className="flex-1 h-9 px-3 rounded-lg border border-border bg-bg text-fg text-sm khmer-safe"
                    />
                    <button
                      type="button"
                      onClick={postDiscussion}
                      className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe"
                    >
                      <Send className="w-3.5 h-3.5" /> {t("Post")}
                    </button>
                  </div>
                  {discussions.length === 0 ? (
                    <div className="text-xs text-fg-muted flex items-center gap-1.5">
                      <MessageSquare className="w-4 h-4" /> No questions yet. Be the first to ask!
                    </div>
                  ) : (
                    <div className="space-y-2.5">
                      {discussions.map((d) => (
                        <div key={d.id} className={`rounded-xl p-3 border text-fg space-y-1 ${d.is_instructor_answer ? "border-success/30 bg-success-soft/40" : "border-border bg-muted/50"}`}>
                          <div className="flex items-center gap-2 text-xs">
                            <span className="font-semibold">{d.user_name}</span>
                            {d.is_instructor_answer && <Badge tone="success">Instructor</Badge>}
                            <span className="text-fg-muted tabular-nums">{String(d.created_at).slice(0, 16).replace("T", " ")}</span>
                          </div>
                          <p className="text-sm khmer-safe">{d.body}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Right Lesson Sidebar */}
        <aside className="rounded-2xl border border-border bg-card overflow-hidden">
          <div className="p-4 border-b border-border space-y-2">
            <div className="font-bold text-sm leading-snug khmer-safe">{bi(course.title_en, course.title_kh, locale)}</div>
            <div className="h-2 rounded-full bg-muted overflow-hidden">
              <div className="h-full bg-success transition-all" style={{ width: `${Math.min(100, pct)}%` }} />
            </div>
            <div className="text-xs text-fg-muted tabular-nums">{t("Progress")}: {pct.toFixed(2)}%</div>
          </div>
          <div className="divide-y divide-border max-h-[60vh] overflow-y-auto">
            {(course.modules || []).map((mod: any) => (
              <div key={mod.id} className="p-3 space-y-1">
                <div className="text-xs font-bold text-fg-muted uppercase tracking-wider px-2 py-1 khmer-safe">
                  {bi(mod.title_en, mod.title_kh, locale)}
                </div>
                {(mod.lessons || []).map((l: any) => {
                  const isAct = activeLesson?.id === l.id;
                  return (
                    <button
                      key={l.id}
                      type="button"
                      onClick={() => selectLesson(l)}
                      className={`w-full flex items-center gap-2.5 px-2.5 py-2 rounded-lg text-left text-sm transition ${
                        isAct ? "bg-accent text-primary font-semibold" : "hover:bg-muted"
                      }`}
                    >
                      {l.is_completed ? (
                        <CheckCircle2 className="w-4 h-4 text-success shrink-0" />
                      ) : l.type === "video" ? (
                        <Play className="w-4 h-4 text-fg-muted shrink-0" />
                      ) : l.type === "quiz" ? (
                        <HelpCircle className="w-4 h-4 text-fg-muted shrink-0" />
                      ) : (
                        <FileText className="w-4 h-4 text-fg-muted shrink-0" />
                      )}
                      <span className="truncate khmer-safe">{bi(l.title_en, l.title_kh, locale)}</span>
                    </button>
                  );
                })}
              </div>
            ))}
          </div>
        </aside>
      </div>
    </div>
  );
}
