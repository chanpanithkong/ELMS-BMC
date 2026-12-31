"use client";
import { useEffect, useState } from "react";
import { Settings, ShieldCheck, Plus, Unlock } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, Modal, PageHeader, Section, Select, StatCard } from "@/components/ui";
import { RbacMatrixPanel } from "@/components/settings/rbac-matrix-panel";
import { TableSkeleton } from "@/components/skeletons";

export default function SettingsPage() {
  const { t } = useAdminAuth();
  const [tab, setTab] = useState<"general" | "users" | "rbac" | "health" | "audit">("general");
  const [settings, setSettings] = useState<any>(null);
  const [health, setHealth] = useState<any>(null);
  const [audits, setAudits] = useState<any[]>([]);
  const [users, setUsers] = useState<any[]>([]);
  const [userOpen, setUserOpen] = useState(false);
  const [uForm, setUForm] = useState({ full_name: "", email: "", password: "", role: "student" });
  const [fxInput, setFxInput] = useState("4100");
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/settings"),
      apiFetch("/api/v1/system/health"),
      apiFetch("/api/v1/audit-logs"),
      apiFetch("/api/v1/users"),
    ]).then(([s, h, a, u]) => {
      setSettings(s);
      setHealth(h);
      setAudits(a);
      setUsers(u || []);
      if (s?.academy?.default_exchange_rate) setFxInput(s.academy.default_exchange_rate);
    });

  useEffect(() => { load(); }, []);

  const updateFx = async () => {
    await apiFetch("/api/v1/settings/exchange-rates", { method: "POST", body: JSON.stringify({ rate: Number(fxInput) }) });
    setMsg(`Exchange rate updated to 1 USD = ${fxInput} KHR`);
    await load();
  };

  const verifyChain = async () => {
    const res = await apiFetch("/api/v1/audit-logs/verify", { method: "POST" });
    setMsg(res.valid ? `Audit chain VALID (${res.checked} rows verified).` : `BROKEN at ${res.broken_id}: ${res.reason}`);
  };

  const createUser = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/v1/users", { method: "POST", body: JSON.stringify(uForm) });
      setUserOpen(false);
      setUForm({ full_name: "", email: "", password: "", role: "student" });
      setMsg("User created!");
      await load();
    } catch (ex: any) { setMsg(ex.message); }
  };

  const toggleUserActive = async (u: any) => {
    await apiFetch(`/api/v1/users/${u.id}`, { method: "PATCH", body: JSON.stringify({ is_active: !u.is_active }) });
    setMsg(`User ${u.is_active ? "deactivated" : "activated"}.`);
    await load();
  };

  const unlockUser = async (uId: string) => {
    await apiFetch(`/api/v1/users/${uId}/unlock`, { method: "POST" });
    setMsg("User account unlocked.");
    await load();
  };

  if (!settings) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<Settings className="w-5 h-5" />}
        title={t("Settings & RBAC")}
        subtitle="Academy profile, users CRUD, exchange rates, 3-view RBAC Matrix & audit chain"
        action={
          tab === "users" ? (
            <button type="button" onClick={() => setUserOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
              <Plus className="w-4 h-4" /> {t("New User")}
            </button>
          ) : undefined
        }
      />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
        <StatCard label={t("Exchange Rate")} value={`៛${settings.academy?.default_exchange_rate}`} tone="info" />
        <StatCard label={t("Signed HLS TTL")} value={`${settings.academy?.signed_url_ttl_secs}s`} tone="success" />
        <StatCard label={t("Backup Sidecar")} value={health?.integrations?.PG_BACKUP?.ok ? "Active" : "Pending"} subvalue={health?.integrations?.PG_BACKUP?.latest || "No dump yet"} tone={health?.integrations?.PG_BACKUP?.ok ? "success" : "warning"} />
        <StatCard label={t("Audit Events")} value={audits.length} tone="info" />
      </div>

      <div className="flex flex-wrap gap-1 bg-muted p-1 rounded-xl w-fit">
        {([
          ["general", "Academy & Adapters"],
          ["users", `Users (${users.length})`],
          ["rbac", t("RBAC Matrix")],
          ["health", "System & Jobs"],
          ["audit", "Audit Trail"],
        ] as const).map(([k, label]) => (
          <button key={k} type="button" onClick={() => setTab(k)} className={`px-4 py-1.5 rounded-lg text-xs font-semibold khmer-safe ${tab === k ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
            {label}
          </button>
        ))}
      </div>

      {tab === "general" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
          <Section title={t("Dual-Currency Exchange Rate")}>
            <div className="flex gap-2 items-center">
              <span className="text-sm font-medium">1 USD =</span>
              <input type="number" value={fxInput} onChange={(e) => setFxInput(e.target.value)} className="h-9 px-3 rounded-lg border border-border bg-bg text-sm w-32 tabular-nums" />
              <span className="text-sm">KHR</span>
              <button type="button" onClick={updateFx} className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">{t("Save")}</button>
            </div>
          </Section>

          <Section title={t("Integration Adapters")} flush>
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Provider")}</th>
                  <th className="p-3 khmer-safe">{t("Adapter")}</th>
                  <th className="p-3 khmer-safe">{t("Mode")}</th>
                  <th className="p-3 khmer-safe">{t("Active")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {(settings.integrations || []).map((it: any) => (
                  <tr key={it.id}>
                    <td className="p-3 font-medium">{it.provider_type}</td>
                    <td className="p-3 font-mono">{it.adapter_name}</td>
                    <td className="p-3 uppercase">{it.mode}</td>
                    <td className="p-3"><Badge tone={it.is_active ? "success" : "neutral"}>{it.is_active ? "Active" : "Standby"}</Badge></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </Section>
        </div>
      )}

      {tab === "users" && (
        <Section title={`Users (${users.length})`} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("User")}</th>
                  <th className="p-3 khmer-safe">{t("Email")}</th>
                  <th className="p-3 khmer-safe">{t("Role")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {users.map((u) => (
                  <tr key={u.id}>
                    <td className="p-3 font-semibold">{u.full_name}</td>
                    <td className="p-3 text-xs text-fg-muted">{u.email}</td>
                    <td className="p-3"><Badge tone="info">{u.role} ({u.rbac_roles?.join(",")})</Badge></td>
                    <td className="p-3">
                      <Badge tone={u.locked ? "danger" : u.is_active ? "success" : "neutral"}>
                        {u.locked ? "Locked" : u.is_active ? "Active" : "Inactive"}
                      </Badge>
                    </td>
                    <td className="p-3 text-right space-x-1.5 whitespace-nowrap">
                      {u.locked && (
                        <button type="button" onClick={() => unlockUser(u.id)} className="h-7 px-2.5 rounded-lg border border-warning/40 text-warning text-xs font-semibold inline-flex items-center gap-1">
                          <Unlock className="w-3 h-3" /> Unlock
                        </button>
                      )}
                      <button type="button" onClick={() => toggleUserActive(u)} className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold">
                        {u.is_active ? "Deactivate" : "Activate"}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "rbac" && <RbacMatrixPanel />}

      {tab === "health" && (
        <Section title={t("ARQ Background Jobs")} flush>
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                <th className="p-3 khmer-safe">{t("Job Key")}</th>
                <th className="p-3 khmer-safe">{t("Type")}</th>
                <th className="p-3 khmer-safe">{t("Status")}</th>
                <th className="p-3 khmer-safe">{t("Attempts")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {(settings.arq_jobs || []).map((j: any) => (
                <tr key={j.id}>
                  <td className="p-3 font-mono">{j.job_key}</td>
                  <td className="p-3">{j.job_type}</td>
                  <td className="p-3"><Badge tone={j.status === "succeeded" ? "success" : j.status === "failed" ? "danger" : "warning"}>{j.status}</Badge></td>
                  <td className="p-3 tabular-nums">{j.attempts}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>
      )}

      {tab === "audit" && (
        <Section
          title={t("Immutable Hash-Chained Audit Trail")}
          actions={
            <button type="button" onClick={verifyChain} className="h-8 px-3 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
              <ShieldCheck className="w-3.5 h-3.5" /> {t("Verify Audit Chain")}
            </button>
          }
          flush
        >
          <div className="overflow-x-auto max-h-[60vh]">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Event")}</th>
                  <th className="p-3 khmer-safe">{t("Entity")}</th>
                  <th className="p-3 khmer-safe">{t("Actor")}</th>
                  <th className="p-3 khmer-safe">{t("SHA-256 Hash")}</th>
                  <th className="p-3 khmer-safe">{t("Time")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {audits.map((a) => (
                  <tr key={a.id}>
                    <td className="p-3 font-mono font-semibold text-primary">{a.event_type}</td>
                    <td className="p-3">{a.entity_type || "—"}</td>
                    <td className="p-3">{a.actor}</td>
                    <td className="p-3 font-mono text-fg-muted">{a.row_hash}…</td>
                    <td className="p-3">{String(a.created_at).slice(0, 19).replace("T", " ")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      <Modal open={userOpen} onClose={() => setUserOpen(false)} title={t("New User")}>
        <form onSubmit={createUser} className="space-y-3">
          <input required placeholder={t("Full Name")} value={uForm.full_name} onChange={(e) => setUForm({ ...uForm, full_name: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required type="email" placeholder={t("Email")} value={uForm.email} onChange={(e) => setUForm({ ...uForm, email: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required type="password" minLength={8} placeholder={t("Password")} value={uForm.password} onChange={(e) => setUForm({ ...uForm, password: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <Select value={uForm.role} onChange={(v) => setUForm({ ...uForm, role: v })} options={[{ value: "student", label: "Student" }, { value: "instructor", label: "Instructor" }, { value: "admin", label: "Admin" }]} />
          <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </form>
      </Modal>
    </div>
  );
}
