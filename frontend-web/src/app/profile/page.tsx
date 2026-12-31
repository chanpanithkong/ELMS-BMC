"use client";
import { useEffect, useState } from "react";
import { Megaphone, MessageSquare, Plus, Send } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { bi } from "@/lib/i18n";
import { useWebAuth } from "@/components/auth-provider";
import { Badge, Select } from "@/components/ui";
import { PageSkeleton } from "@/components/skeletons";

export default function ProfilePage() {
  const { user, loading, locale, refreshMe, t } = useWebAuth();
  const [fullName, setFullName] = useState("");
  const [phone, setPhone] = useState("");
  const [reminders, setReminders] = useState(true);
  const [msg, setMsg] = useState("");

  // Announcements & Support Tickets
  const [announcements, setAnnouncements] = useState<any[]>([]);
  const [tickets, setTickets] = useState<any[]>([]);
  const [selectedTicket, setSelectedTicket] = useState<any>(null);
  const [tktSubject, setTktSubject] = useState("");
  const [tktCategory, setTktCategory] = useState("general");
  const [tktBody, setTktBody] = useState("");
  const [replyBody, setReplyBody] = useState("");

  const loadExtras = () =>
    Promise.all([
      apiFetch("/api/v1/announcements"),
      apiFetch("/api/v1/support/tickets"),
    ]).then(([a, tk]) => {
      setAnnouncements(a || []);
      setTickets(tk || []);
    }).catch(() => {});

  useEffect(() => {
    if (user) {
      setFullName(user.full_name || "");
      setPhone(user.phone || "");
      setReminders(user.reminders_opt_in !== false);
      loadExtras();
    }
  }, [user]);

  const save = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch("/api/v1/auth/me", {
      method: "PATCH",
      body: JSON.stringify({ full_name: fullName, phone: phone || undefined, reminders_opt_in: reminders }),
    });
    await refreshMe();
    setMsg("Profile updated!");
  };

  const openTicket = async (id: string) => {
    const det = await apiFetch(`/api/v1/support/tickets/${id}`);
    setSelectedTicket(det);
  };

  const createTicket = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!tktSubject.trim() || !tktBody.trim()) return;
    await apiFetch("/api/v1/support/tickets", {
      method: "POST",
      body: JSON.stringify({ subject: tktSubject.trim(), category: tktCategory, priority: "normal", body: tktBody.trim() }),
    });
    setTktSubject("");
    setTktBody("");
    await loadExtras();
  };

  const sendReply = async () => {
    if (!selectedTicket || !replyBody.trim()) return;
    await apiFetch(`/api/v1/support/tickets/${selectedTicket.id}/reply`, {
      method: "POST",
      body: JSON.stringify({ body: replyBody.trim() }),
    });
    setReplyBody("");
    await openTicket(selectedTicket.id);
  };

  if (loading || !user) return <PageSkeleton />;

  return (
    <div className="max-w-5xl mx-auto px-4 py-10 space-y-8">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-start">
        <div className="space-y-4">
          <h1 className="text-2xl font-extrabold khmer-safe">{t("Profile")}</h1>
          <form onSubmit={save} className="rounded-2xl border border-border bg-card p-6 space-y-4">
            <div className="space-y-1">
              <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Full Name")}</div>
              <input value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
            </div>
            <div className="space-y-1">
              <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Phone")}</div>
              <input value={phone} onChange={(e) => setPhone(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
            </div>
            <button
              type="button"
              onClick={() => setReminders((r) => !r)}
              className={`w-full flex items-center justify-between px-4 py-3 rounded-xl border text-sm ${reminders ? "border-success/30 bg-success-soft text-success" : "border-border bg-muted text-fg-muted"}`}
            >
              <span>Daily Telegram Study-Streak Reminders</span>
              <span className="font-bold">{reminders ? "ON" : "OFF"}</span>
            </button>
            {msg && <div className="text-xs text-success font-medium">{msg}</div>}
            <button type="submit" className="h-10 px-6 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">
              {t("Save")}
            </button>
          </form>
        </div>

        {/* Academy Announcements */}
        <div className="space-y-4">
          <h2 className="text-xl font-bold flex items-center gap-2 khmer-safe">
            <Megaphone className="w-5 h-5 text-primary" /> {t("Announcements")}
          </h2>
          <div className="rounded-2xl border border-border bg-card divide-y divide-border">
            {announcements.length === 0 ? (
              <div className="p-6 text-sm text-fg-muted">No announcements right now.</div>
            ) : (
              announcements.map((a) => (
                <div key={a.id} className="p-4 space-y-1">
                  <div className="font-bold text-sm khmer-safe">{bi(a.title_en, a.title_kh || a.title_en, locale)}</div>
                  <p className="text-xs text-fg-muted khmer-safe">{bi(a.body_en, a.body_kh || a.body_en, locale)}</p>
                </div>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Support Tickets */}
      <div className="space-y-4">
        <h2 className="text-xl font-bold flex items-center gap-2 khmer-safe">
          <MessageSquare className="w-5 h-5 text-primary" /> {t("Support Tickets")}
        </h2>
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 items-start">
          <form onSubmit={createTicket} className="rounded-2xl border border-border bg-card p-5 space-y-3">
            <div className="text-sm font-bold khmer-safe">{t("New Ticket")}</div>
            <input required value={tktSubject} onChange={(e) => setTktSubject(e.target.value)} placeholder={t("Subject")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
            <Select
              value={tktCategory}
              onChange={setTktCategory}
              options={[
                { value: "general", label: "General" },
                { value: "payment", label: "Payment / KHQR" },
                { value: "video", label: "Video Playback" },
                { value: "quiz", label: "Quiz / Grading" },
                { value: "certificate", label: "Certificate" },
                { value: "account", label: "Account" },
              ]}
            />
            <textarea required rows={3} value={tktBody} onChange={(e) => setTktBody(e.target.value)} placeholder={t("Describe your issue...")} className="w-full p-3 rounded-lg border border-border bg-bg text-sm khmer-safe" />
            <button type="submit" className="w-full h-9 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center justify-center gap-1 khmer-safe">
              <Plus className="w-3.5 h-3.5" /> {t("Submit Ticket")}
            </button>
          </form>

          <div className="lg:col-span-2 grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="rounded-2xl border border-border bg-card divide-y divide-border">
              {tickets.length === 0 ? (
                <div className="p-5 text-sm text-fg-muted">No support tickets yet.</div>
              ) : (
                tickets.map((tk) => (
                  <button
                    key={tk.id}
                    type="button"
                    onClick={() => openTicket(tk.id)}
                    className={`w-full text-left p-4 hover:bg-muted/50 space-y-1 transition ${selectedTicket?.id === tk.id ? "bg-accent/40" : ""}`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-mono text-xs text-primary">{tk.doc_no}</span>
                      <Badge tone={tk.status === "resolved" || tk.status === "closed" ? "success" : "info"}>{tk.status}</Badge>
                    </div>
                    <div className="font-semibold text-sm truncate">{tk.subject}</div>
                  </button>
                ))
              )}
            </div>

            <div className="rounded-2xl border border-border bg-card p-4 space-y-3">
              {!selectedTicket ? (
                <div className="text-sm text-fg-muted">Select a ticket to view messages and reply.</div>
              ) : (
                <>
                  <div className="flex items-center justify-between gap-2 pb-2 border-b border-border">
                    <div className="font-bold text-sm truncate">{selectedTicket.subject}</div>
                    <Badge tone={selectedTicket.status === "resolved" ? "success" : "warning"}>{selectedTicket.status}</Badge>
                  </div>
                  <div className="space-y-2 max-h-60 overflow-y-auto">
                    {(selectedTicket.messages || []).map((m: any) => (
                      <div key={m.id} className={`rounded-xl p-3 text-xs space-y-1 ${m.sender_role === "student" ? "bg-muted" : "bg-info-soft text-info"}`}>
                        <div className="font-semibold">{m.sender_name}</div>
                        <p className="text-fg khmer-safe">{m.body}</p>
                      </div>
                    ))}
                  </div>
                  <div className="flex gap-2">
                    <input value={replyBody} onChange={(e) => setReplyBody(e.target.value)} placeholder={t("Write a reply...")} className="flex-1 h-9 px-3 rounded-lg border border-border bg-bg text-xs khmer-safe" />
                    <button type="button" onClick={sendReply} className="h-9 px-3 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
                      <Send className="w-3.5 h-3.5" /> {t("Send")}
                    </button>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
