"use client";
import { useEffect, useState } from "react";
import { MessageSquare, Megaphone, Plus, Send, Lock } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function EngagementPage() {
  const { t } = useAdminAuth();
  const [tab, setTab] = useState<"tickets" | "announcements">("tickets");
  const [tickets, setTickets] = useState<any[] | null>(null);
  const [active, setActive] = useState<any>(null);
  const [replyBody, setReplyBody] = useState("");
  const [internalNote, setInternalNote] = useState(false);
  const [announcements, setAnnouncements] = useState<any[]>([]);
  const [annForm, setAnnForm] = useState({ title_en: "", title_kh: "", body_en: "", body_kh: "" });
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/support/tickets"),
      apiFetch("/api/v1/announcements"),
    ]).then(([tk, an]) => {
      setTickets(tk || []);
      setAnnouncements(an || []);
    });

  useEffect(() => { load(); }, []);

  const openTicket = async (id: string) => {
    const det = await apiFetch(`/api/v1/support/tickets/${id}`);
    setActive(det);
  };

  const sendReply = async () => {
    if (!active || !replyBody.trim()) return;
    await apiFetch(`/api/v1/support/tickets/${active.id}/reply`, {
      method: "POST",
      body: JSON.stringify({ body: replyBody.trim(), is_internal_note: internalNote }),
    });
    setReplyBody("");
    setMsg(internalNote ? "Internal staff note saved." : "Reply sent to student.");
    await openTicket(active.id);
    await load();
  };

  const setStatus = async (status: "resolved" | "closed" | "in_progress") => {
    if (!active) return;
    await apiFetch(`/api/v1/support/tickets/${active.id}/status`, {
      method: "POST",
      body: JSON.stringify({ status }),
    });
    setMsg(`Ticket marked ${status}.`);
    await openTicket(active.id);
    await load();
  };

  const createAnnouncement = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/v1/announcements", {
      method: "POST",
      body: JSON.stringify(annForm),
    });
    setAnnForm({ title_en: "", title_kh: "", body_en: "", body_kh: "" });
    setMsg("Announcement published!");
    await load();
  };

  if (!tickets) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<MessageSquare className="w-5 h-5" />}
        title={t("Engagement & Support")}
        subtitle="Academy announcements & split-view student support inbox with private staff notes"
      />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="flex gap-1 bg-muted p-1 rounded-xl w-fit">
        <button type="button" onClick={() => setTab("tickets")} className={`px-4 py-1.5 rounded-lg text-xs font-semibold ${tab === "tickets" ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
          Support Tickets ({tickets.length})
        </button>
        <button type="button" onClick={() => setTab("announcements")} className={`px-4 py-1.5 rounded-lg text-xs font-semibold ${tab === "announcements" ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
          Announcements ({announcements.length})
        </button>
      </div>

      {tab === "tickets" ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-start">
          <Section title={t("Inbox")} flush>
            <div className="divide-y divide-border max-h-[65vh] overflow-y-auto">
              {tickets.map((tk) => (
                <button
                  key={tk.id}
                  type="button"
                  onClick={() => openTicket(tk.id)}
                  className={`w-full text-left p-4 hover:bg-muted/50 space-y-1 transition ${active?.id === tk.id ? "bg-accent/40" : ""}`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-xs text-primary">{tk.doc_no}</span>
                    <Badge tone={tk.status === "resolved" || tk.status === "closed" ? "success" : "warning"}>{tk.status}</Badge>
                  </div>
                  <div className="font-semibold text-sm truncate">{tk.subject}</div>
                  <div className="text-xs text-fg-muted">{tk.student_name} · {tk.category}</div>
                </button>
              ))}
            </div>
          </Section>

          <div className="lg:col-span-2">
            <Section
              title={active ? `${active.doc_no} — ${active.subject}` : "Select a ticket"}
              actions={
                active && (
                  <div className="flex gap-1.5">
                    <button type="button" onClick={() => setStatus("resolved")} className="h-7 px-2.5 rounded-lg bg-success text-white text-xs font-semibold">Resolve</button>
                    <button type="button" onClick={() => setStatus("closed")} className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold">Close</button>
                  </div>
                )
              }
            >
              {!active ? (
                <div className="text-sm text-fg-muted py-12 text-center">Choose a support ticket from the left inbox to respond.</div>
              ) : (
                <div className="space-y-4">
                  <div className="space-y-2.5 max-h-[45vh] overflow-y-auto">
                    {(active.messages || []).map((m: any) => (
                      <div
                        key={m.id}
                        className={`rounded-xl p-3.5 text-sm border space-y-1 ${
                          m.is_internal_note
                            ? "border-warning/40 bg-warning-soft/50"
                            : m.sender_role === "student"
                            ? "border-border bg-muted/50"
                            : "border-info/30 bg-info-soft/50"
                        }`}
                      >
                        <div className="flex items-center justify-between text-xs">
                          <span className="font-semibold inline-flex items-center gap-1.5">
                            {m.sender_name}
                            {m.is_internal_note && <Badge tone="warning"><Lock className="w-3 h-3 inline mr-0.5" /> Internal Note</Badge>}
                          </span>
                          <span className="text-fg-muted tabular-nums">{String(m.created_at).slice(0, 16).replace("T", " ")}</span>
                        </div>
                        <p className="khmer-safe">{m.body}</p>
                      </div>
                    ))}
                  </div>
                  <div className="space-y-2 pt-3 border-t border-border">
                    <textarea rows={3} value={replyBody} onChange={(e) => setReplyBody(e.target.value)} placeholder={t("Type your response or internal staff note...")} className="w-full p-3 rounded-xl border border-border bg-bg text-sm khmer-safe" />
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <button
                        type="button"
                        onClick={() => setInternalNote((v) => !v)}
                        className={`h-8 px-3 rounded-lg border text-xs font-semibold inline-flex items-center gap-1 ${internalNote ? "border-warning/40 bg-warning-soft text-warning" : "border-border bg-muted text-fg-muted"}`}
                      >
                        <Lock className="w-3 h-3" /> Internal Note: {internalNote ? "ON (Hidden from student)" : "OFF"}
                      </button>
                      <button type="button" onClick={sendReply} className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5">
                        <Send className="w-3.5 h-3.5" /> Send Reply
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </Section>
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5 items-start">
          <Section title={t("New Announcement")}>
            <form onSubmit={createAnnouncement} className="space-y-3">
              <input required placeholder={t("English Title")} value={annForm.title_en} onChange={(e) => setAnnForm({ ...annForm, title_en: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
              <input placeholder={t("Khmer Title")} value={annForm.title_kh} onChange={(e) => setAnnForm({ ...annForm, title_kh: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
              <textarea required rows={3} placeholder={t("Message (EN)")} value={annForm.body_en} onChange={(e) => setAnnForm({ ...annForm, body_en: e.target.value })} className="w-full p-2.5 rounded-lg border border-border bg-bg text-xs" />
              <textarea rows={3} placeholder={t("Message (KH)")} value={annForm.body_kh} onChange={(e) => setAnnForm({ ...annForm, body_kh: e.target.value })} className="w-full p-2.5 rounded-lg border border-border bg-bg text-xs khmer-safe" />
              <button type="submit" className="w-full h-9 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center justify-center gap-1">
                <Plus className="w-3.5 h-3.5" /> Publish Announcement
              </button>
            </form>
          </Section>

          <div className="lg:col-span-2">
            <Section title={`Published Announcements (${announcements.length})`} flush>
              <div className="divide-y divide-border">
                {announcements.map((a) => (
                  <div key={a.id} className="p-4 space-y-1">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold text-sm inline-flex items-center gap-1.5"><Megaphone className="w-4 h-4 text-primary" /> {a.title_en}</span>
                      <Badge tone="success">{a.status}</Badge>
                    </div>
                    {a.title_kh && <div className="text-xs font-medium text-fg-muted khmer-safe">{a.title_kh}</div>}
                    <p className="text-xs text-fg-muted">{a.body_en}</p>
                  </div>
                ))}
              </div>
            </Section>
          </div>
        </div>
      )}
    </div>
  );
}
