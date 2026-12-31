"use client";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { QRCodeSVG } from "qrcode.react";
import { ShieldCheck, ShieldAlert, Printer } from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useWebAuth } from "@/components/auth-provider";
import { Badge } from "@/components/ui";
import { PageSkeleton } from "@/components/skeletons";

export default function VerifyCodePage() {
  const { code } = useParams<{ code: string }>();
  const { locale, t } = useWebAuth();
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    apiFetch(`/api/v1/public/verify/${code}?locale=${locale}`)
      .then(setData)
      .catch((e) => setError(e.message));
  }, [code, locale]);

  if (!data && !error) return <PageSkeleton />;
  if (error) {
    return (
      <div className="max-w-xl mx-auto px-4 py-16 text-center space-y-4">
        <div className="w-16 h-16 mx-auto rounded-2xl bg-danger-soft text-danger flex items-center justify-center">
          <ShieldAlert className="w-9 h-9" />
        </div>
        <h1 className="text-2xl font-bold text-danger">Certificate Not Found</h1>
        <p className="text-sm text-fg-muted">{error}</p>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto px-4 py-12">
      <div className="rounded-3xl border border-border bg-card shadow-lg p-8 text-center space-y-5">
        <div className={`w-16 h-16 mx-auto rounded-2xl flex items-center justify-center ${data.verified ? "bg-success-soft text-success" : "bg-danger-soft text-danger"}`}>
          {data.verified ? <ShieldCheck className="w-9 h-9" /> : <ShieldAlert className="w-9 h-9" />}
        </div>
        <div>
          <Badge tone={data.verified ? "success" : "danger"} dot>
            {data.verified ? t("Verified Authentic") : t("Revoked")}
          </Badge>
        </div>
        <h1 className="text-3xl font-extrabold">{data.student_name}</h1>
        <div className="space-y-1">
          <div className="text-lg font-bold text-primary">{data.course_title_en}</div>
          <div className="text-base text-fg-muted khmer-safe">{data.course_title_kh}</div>
        </div>
        <div className="grid grid-cols-2 gap-4 pt-4 border-t border-border text-sm">
          <div>
            <div className="text-xs text-fg-muted khmer-safe">{t("Certificate Code")}</div>
            <div className="font-mono font-bold">{data.certificate_code}</div>
          </div>
          <div>
            <div className="text-xs text-fg-muted khmer-safe">{t("Issue Date")}</div>
            <div className="font-semibold tabular-nums">{data.issued_at ? String(data.issued_at).slice(0, 10) : "—"}</div>
          </div>
        </div>
        {data.revoked_reason && (
          <div className="rounded-xl border border-danger/30 bg-danger-soft text-danger px-4 py-2.5 text-sm">
            Revocation reason: {data.revoked_reason}
          </div>
        )}
        <div className="flex justify-center pt-2">
          <div className="p-3 bg-white rounded-xl border border-border">
            <QRCodeSVG value={data.qr_verify_url || `http://localhost:8080/en/verify/${data.certificate_code}`} size={108} />
          </div>
        </div>
        <button type="button" onClick={() => window.print()} className="h-9 px-4 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1.5">
          <Printer className="w-3.5 h-3.5" /> Print Verification
        </button>
      </div>
    </div>
  );
}
