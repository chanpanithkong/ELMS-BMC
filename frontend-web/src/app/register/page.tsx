"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { apiFetch } from "@/lib/api";
import { useWebAuth } from "@/components/auth-provider";

export default function RegisterPage() {
  const { loginWithToken, locale, t } = useWebAuth();
  const router = useRouter();
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch("/api/v1/auth/register", {
        method: "POST",
        body: JSON.stringify({ full_name: fullName, email, phone: phone || undefined, password, preferred_locale: locale }),
      });
      loginWithToken(res.access_token, res.refresh_token, res.user);
      router.push("/my-learning");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-12">
      <div className="rounded-3xl border border-border bg-card p-8 shadow-lg space-y-5">
        <h1 className="text-2xl font-extrabold text-center khmer-safe">{t("Register")}</h1>
        <form onSubmit={submit} className="space-y-3.5">
          <div className="space-y-1">
            <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Full Name")}</div>
            <input required value={fullName} onChange={(e) => setFullName(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
          </div>
          <div className="space-y-1">
            <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Email")}</div>
            <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
          </div>
          <div className="space-y-1">
            <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Phone")}</div>
            <input value={phone} onChange={(e) => setPhone(e.target.value)} placeholder="012 345 678" className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
          </div>
          <div className="space-y-1">
            <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Password")}</div>
            <input type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
          </div>
          {error && <div className="rounded-lg bg-danger-soft text-danger px-3 py-2 text-xs">{error}</div>}
          <button type="submit" disabled={busy} className="w-full h-11 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">
            {busy ? t("Loading...") : t("Register")}
          </button>
        </form>
        <div className="text-center text-xs text-fg-muted">
          Already registered? <Link href="/login" className="text-primary font-semibold hover:underline khmer-safe">{t("Sign In")}</Link>
        </div>
      </div>
    </div>
  );
}
