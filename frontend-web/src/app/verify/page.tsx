"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { ShieldCheck } from "lucide-react";
import { useWebAuth } from "@/components/auth-provider";

export default function VerifyIndexPage() {
  const { t } = useWebAuth();
  const [code, setCode] = useState("ELMS-2026-000142");
  const router = useRouter();

  return (
    <div className="max-w-xl mx-auto px-4 py-16 space-y-6 text-center">
      <div className="w-16 h-16 mx-auto rounded-2xl bg-success-soft text-success flex items-center justify-center">
        <ShieldCheck className="w-9 h-9" />
      </div>
      <h1 className="text-3xl font-extrabold khmer-safe">{t("Verify Certificate")}</h1>
      <p className="text-sm text-fg-muted">Enter the unique certificate code printed on the graduate PDF to verify its authenticity.</p>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (code.trim()) router.push(`/verify/${code.trim()}`);
        }}
        className="flex gap-2"
      >
        <input
          value={code}
          onChange={(e) => setCode(e.target.value)}
          placeholder={t("Enter certificate code")}
          className="flex-1 h-11 px-4 rounded-xl border border-border bg-card text-sm font-mono"
        />
        <button type="submit" className="h-11 px-5 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe whitespace-nowrap">
          {t("Check Code")}
        </button>
      </form>
    </div>
  );
}
