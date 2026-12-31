"use client";
import { useEffect, useState } from "react";
import { Shield, KeyRound, User, Lock } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";

export default function AccountPage() {
  const { user, t } = useAdminAuth();
  const [sessions, setSessions] = useState<any[]>([]);
  const [history, setHistory] = useState<any[]>([]);
  const [mfaSetup, setMfaSetup] = useState<any>(null);
  const [totp, setTotp] = useState("");
  const [curPwd, setCurPwd] = useState("");
  const [newPwd, setNewPwd] = useState("");
  const [msg, setMsg] = useState("");
  const [err, setErr] = useState("");

  useEffect(() => {
    apiFetch("/api/v1/auth/sessions").then(setSessions).catch(() => {});
    apiFetch("/api/v1/auth/login-history").then(setHistory).catch(() => {});
  }, []);

  const startMfa = async () => {
    const res = await apiFetch("/api/v1/auth/mfa/enrol", { method: "POST" });
    setMfaSetup(res);
  };

  const confirmMfa = async () => {
    setErr("");
    try {
      await apiFetch(`/api/v1/auth/mfa/verify?code=${totp}`, { method: "POST" });
      setMsg("TOTP 2FA enabled!");
      setMfaSetup(null);
    } catch (e: any) {
      setErr(e.message);
    }
  };

  const changePwd = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr("");
    setMsg("");
    try {
      await apiFetch("/api/v1/auth/change-password", {
        method: "POST",
        body: JSON.stringify({ current_password: curPwd, new_password: newPwd }),
      });
      setCurPwd("");
      setNewPwd("");
      setMsg("Password updated successfully!");
    } catch (ex: any) {
      setErr(ex.message);
    }
  };

  return (
    <div className="space-y-5">
      <PageHeader icon={<User className="w-5 h-5" />} title={t("My Account")} subtitle="Security, password change, TOTP 2FA authenticator, sessions & login history" />
      {msg && <div className="rounded-xl bg-success-soft text-success px-4 py-2 text-xs font-medium">{msg}</div>}
      {err && <div className="rounded-xl bg-danger-soft text-danger px-4 py-2 text-xs font-medium">{err}</div>}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <Section title={t("Identity & Two-Factor Authentication (TOTP)")}>
          <div className="space-y-3 text-sm">
            <div><strong>{user?.full_name}</strong> · {user?.email}</div>
            <div>Roles: <Badge tone="info">{user?.rbac_roles?.join(", ")}</Badge></div>
            <div className="pt-2 border-t border-border space-y-2">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1.5 font-medium"><Shield className="w-4 h-4 text-primary" /> MFA Status</span>
                <Badge tone={user?.mfa_enabled ? "success" : "warning"}>{user?.mfa_enabled ? "Enabled" : "Disabled"}</Badge>
              </div>
              {!mfaSetup ? (
                <button type="button" onClick={startMfa} className="h-9 px-4 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1.5">
                  <KeyRound className="w-3.5 h-3.5" /> Setup Authenticator App
                </button>
              ) : (
                <div className="space-y-2 p-3 rounded-xl bg-muted">
                  <div className="text-xs font-mono break-all">Secret: {mfaSetup.secret}</div>
                  <div className="flex gap-2">
                    <input value={totp} onChange={(e) => setTotp(e.target.value)} placeholder={t("6-digit code")} className="h-9 px-3 rounded-lg border border-border bg-card text-sm w-36" />
                    <button type="button" onClick={confirmMfa} className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold">Verify &amp; Enable</button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </Section>

        <Section title={t("Change Password")}>
          <form onSubmit={changePwd} className="space-y-3">
            <input required type="password" value={curPwd} onChange={(e) => setCurPwd(e.target.value)} placeholder={t("Current Password")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
            <input required type="password" minLength={8} value={newPwd} onChange={(e) => setNewPwd(e.target.value)} placeholder={t("New Password (min 8 chars)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
            <button type="submit" className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5" /> Update Password
            </button>
          </form>
        </Section>

        <Section title={t("Active Sessions")} flush>
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                <th className="p-3 khmer-safe">{t("Client")}</th>
                <th className="p-3 khmer-safe">{t("IP")}</th>
                <th className="p-3 khmer-safe">{t("Status")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {sessions.map((s) => (
                <tr key={s.id}>
                  <td className="p-3 font-medium">{s.client_app}</td>
                  <td className="p-3 font-mono">{s.ip_address || "—"}</td>
                  <td className="p-3"><Badge tone={s.revoked_at ? "neutral" : "success"}>{s.revoked_at ? "Revoked" : "Active"}</Badge></td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>

        <Section title={t("Login History")} flush>
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                <th className="p-3 khmer-safe">{t("Channel")}</th>
                <th className="p-3 khmer-safe">{t("IP")}</th>
                <th className="p-3 khmer-safe">{t("Result")}</th>
                <th className="p-3 khmer-safe">{t("Time")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {history.map((h) => (
                <tr key={h.id}>
                  <td className="p-3 font-medium">{h.channel}</td>
                  <td className="p-3 font-mono">{h.ip_address || "—"}</td>
                  <td className="p-3"><Badge tone={h.succeeded ? "success" : "danger"}>{h.succeeded ? "OK" : h.failure_reason || "Failed"}</Badge></td>
                  <td className="p-3">{String(h.created_at).slice(0, 16).replace("T", " ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>
      </div>
    </div>
  );
}
