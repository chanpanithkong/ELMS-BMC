"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { GraduationCap } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";

export default function AdminLoginPage() {
  const { loginWithToken, t } = useAdminAuth();
  const router = useRouter();
  const [email, setEmail] = useState("admin@elms.ictbmc.kh");
  const [password, setPassword] = useState("Admin@12345");
  const [challenge, setChallenge] = useState("");
  const [totp, setTotp] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      if (challenge) {
        const res = await apiFetch("/api/v1/auth/mfa-verify", {
          method: "POST",
          body: JSON.stringify({ challenge_token: challenge, code: totp }),
        });
        loginWithToken(res.access_token, res.refresh_token, res.user);
        router.push("/dashboard");
        return;
      }
      const res = await apiFetch("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password, client_app: "admin" }),
      });
      if (res.mfa_required) {
        setChallenge(res.challenge_token);
        return;
      }
      if (res.user?.role === "student") {
        setError("Student accounts must sign in on the Public Learning Portal (:8080).");
        return;
      }
      loginWithToken(res.access_token, res.refresh_token, res.user);
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-slate-950 p-4">
      <div className="w-full max-w-md rounded-3xl border border-slate-800 bg-card p-8 shadow-2xl space-y-6">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-2xl bg-sky-500 text-slate-950 flex items-center justify-center">
            <GraduationCap className="w-7 h-7" />
          </div>
          <h1 className="text-2xl font-extrabold">ICT BMC ELMS Console</h1>
          <p className="text-xs text-fg-muted">Admin &amp; Instructor Portal</p>
        </div>

        <form onSubmit={submit} className="space-y-4">
          {!challenge ? (
            <>
              <div className="space-y-1">
                <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Email")}</div>
                <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
              </div>
              <div className="space-y-1">
                <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Password")}</div>
                <input type="password" required value={password} onChange={(e) => setPassword(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
              </div>
            </>
          ) : (
            <div className="space-y-1">
              <div className="text-xs font-medium text-fg-muted">Authenticator 6-digit Code (MFA)</div>
              <input required value={totp} onChange={(e) => setTotp(e.target.value)} placeholder="123456" className="w-full h-11 px-3 rounded-xl border border-border bg-bg text-center text-lg font-mono tracking-widest" />
            </div>
          )}
          {error && <div className="rounded-lg bg-danger-soft text-danger px-3 py-2 text-xs">{error}</div>}
          <button type="submit" disabled={busy} className="w-full h-11 rounded-xl bg-primary text-primary-fg font-semibold text-sm hover:opacity-90 khmer-safe">
            {busy ? t("Loading...") : t("Sign In")}
          </button>
        </form>
      </div>
    </div>
  );
}
