"use client";
import { useEffect, useState } from "react";
import { Send } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section, StatCard } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function TelegramAdminPage() {
  const { t } = useAdminAuth();
  const [data, setData] = useState<any>(null);
  const [msg, setMsg] = useState("");

  const load = () => apiFetch("/api/v1/telegram/commands").then(setData);
  useEffect(() => { load(); }, []);

  const triggerNudges = async () => {
    const res = await apiFetch("/api/v1/telegram/reminders/send-nudges", { method: "POST" });
    setMsg(`Daily streak cron executed: ${res.sent} sent, ${res.skipped} skipped (${res.date}).`);
    await load();
  };

  if (!data) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<Send className="w-5 h-5" />}
        title={t("Telegram Bot")}
        subtitle="Manage /mycourses commands, webhook events & daily 19:00 Asia/Phnom_Penh streak reminders"
        action={
          <button type="button" onClick={triggerNudges} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 khmer-safe">
            <Send className="w-3.5 h-3.5" /> {t("Trigger Daily Nudges")}
          </button>
        }
      />
      {msg && <div className="rounded-xl bg-success-soft text-success px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <StatCard label="Linked Telegram Accounts" value={data.linked_count} tone="info" />
        <StatCard label="Registered Commands" value={data.commands?.length || 0} tone="success" />
        <StatCard label="Recent Webhook Events" value={data.recent_events?.length || 0} tone="info" />
      </div>

      <Section title="Bot Commands" flush>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
              <th className="p-3">Command</th>
              <th className="p-3">Description (EN)</th>
              <th className="p-3">Description (KH)</th>
              <th className="p-3">{t("Status")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {(data.commands || []).map((c: any) => (
              <tr key={c.command}>
                <td className="p-3 font-mono font-bold text-primary">/{c.command}</td>
                <td className="p-3">{c.description_en}</td>
                <td className="p-3 khmer-safe text-fg-muted">{c.description_kh}</td>
                <td className="p-3"><Badge tone={c.is_enabled ? "success" : "neutral"}>{c.is_enabled ? "Enabled" : "Disabled"}</Badge></td>
              </tr>
            ))}
          </tbody>
        </table>
      </Section>
    </div>
  );
}
