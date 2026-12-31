"use client";
import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { GraduationCap } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useWebAuth } from "@/components/auth-provider";

export default function LoginPage() {
  const { loginWithToken, t } = useWebAuth();
  const router = useRouter();
  const [email, setEmail] = useState("student@elms.ictbmc.kh");
  const [password, setPassword] = useState("Student@12345");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const res = await apiFetch("/api/v1/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password, client_app: "web" }),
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
    <div className="max-w-md mx-auto px-4 py-14">
      <div className="rounded-3xl border border-border bg-card p-8 shadow-lg space-y-6">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-2xl bg-primary text-primary-fg flex items-center justify-center">
            <GraduationCap className="w-6 h-6" />
          </div>
          <h1 className="text-2xl font-extrabold khmer-safe">{t("Sign In")}</h1>
          <p className="text-xs text-fg-muted">ICT BMC Digital Academy · Student Portal</p>
        </div>

        <form onSubmit={submit} className="space-y-4">
          <div className="space-y-1">
            <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Email")}</div>
            <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
          </div>
          <div className="space-y-1">
            <div className="text-xs font-medium text-fg-muted khmer-safe">{t("Password")}</div>
            <input type="password" required value={password} onChange={(e) => setPassword(e.target.value)} className="w-full h-10 px-3 rounded-xl border border-border bg-bg text-sm" />
          </div>
          {error && <div className="rounded-lg bg-danger-soft text-danger px-3 py-2 text-xs">{error}</div>}
          <button type="submit" disabled={busy} className="w-full h-11 rounded-xl bg-primary text-primary-fg font-semibold text-sm hover:opacity-90 khmer-safe">
            {busy ? t("Loading...") : t("Sign In")}
          </button>
        </form>

        <div className="text-center text-xs text-fg-muted">
          No account?{" "}
          <Link href="/register" className="text-primary font-semibold hover:underline khmer-safe">
            {t("Register")}
          </Link>
        </div>
      </div>
    </div>
  );
}
