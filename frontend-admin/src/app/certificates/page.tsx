"use client";
import { useEffect, useState } from "react";
import { Award, Download } from "lucide-react";
import { apiFetch, downloadFile } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function CertificatesPage() {
  const { t } = useAdminAuth();
  const [certs, setCerts] = useState<any[] | null>(null);
  const [msg, setMsg] = useState("");

  const load = () => apiFetch("/api/v1/certificates").then(setCerts);
  useEffect(() => { load(); }, []);

  const issue = async (id: string) => {
    await apiFetch(`/api/v1/certificates/${id}/issue`, { method: "POST" });
    setMsg("Certificate PDF generated & issued!"); await load();
  };

  const revoke = async (id: string) => {
    await apiFetch(`/api/v1/certificates/${id}/revoke`, { method: "POST", body: JSON.stringify({ reason: "Revoked by academy admin" }) });
    setMsg("Certificate revoked."); await load();
  };

  if (!certs) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader icon={<Award className="w-5 h-5" />} title={t("Certificates")} subtitle="Issued bilingual QR certificates, async PDF generation & revocations" />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <Section title={`Certificate Register (${certs.length})`} flush>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                <th className="p-3">Code</th>
                <th className="p-3">Graduate</th>
                <th className="p-3">Course</th>
                <th className="p-3">Issued</th>
                <th className="p-3">{t("Status")}</th>
                <th className="p-3 text-right">{t("Actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {certs.map((c) => (
                <tr key={c.id}>
                  <td className="p-3 font-mono text-xs font-bold text-primary">{c.certificate_code}</td>
                  <td className="p-3 font-medium">{c.student_name}</td>
                  <td className="p-3 text-xs"><div>{c.course_title_en}</div><div className="text-fg-muted khmer-safe">{c.course_title_kh}</div></td>
                  <td className="p-3 text-xs">{c.issued_at ? String(c.issued_at).slice(0, 10) : "—"}</td>
                  <td className="p-3"><Badge tone={c.status === "issued" ? "success" : c.status === "queued" ? "warning" : "danger"}>{c.status}</Badge></td>
                  <td className="p-3 text-right space-x-1.5">
                    {c.status === "queued" && (
                      <button type="button" onClick={() => issue(c.id)} className="h-7 px-2.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold">Generate PDF</button>
                    )}
                    <button type="button" onClick={() => downloadFile(`/api/v1/certificates/${c.id}/pdf`, `${c.certificate_code}.pdf`)} className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1">
                      <Download className="w-3 h-3" /> PDF
                    </button>
                    {c.status === "issued" && (
                      <button type="button" onClick={() => revoke(c.id)} className="h-7 px-2.5 rounded-lg border border-danger/30 text-danger text-xs font-semibold hover:bg-danger-soft khmer-safe">{t("Revoke")}</button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Section>
    </div>
  );
}
