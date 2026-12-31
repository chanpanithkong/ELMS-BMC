"use client";
import { useEffect, useState } from "react";
import { BarChart3, Download, FileSpreadsheet } from "lucide-react";
import { apiFetch, downloadFile } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function ReportsPage() {
  const { t } = useAdminAuth();
  const [mode, setMode] = useState<"explorer" | "journal">("explorer");
  const [catalogue, setCatalogue] = useState<any[]>([]);
  const [selected, setSelected] = useState("RPT-01");
  const [report, setReport] = useState<any>(null);
  const [journal, setJournal] = useState<any>(null);

  useEffect(() => {
    apiFetch("/api/v1/reports/catalogue").then(setCatalogue);
    apiFetch("/api/v1/reports/journal").then(setJournal);
  }, []);

  useEffect(() => {
    apiFetch(`/api/v1/reports/run/${selected}?fmt=json`).then(setReport);
  }, [selected]);

  if (!catalogue.length) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<BarChart3 className="w-5 h-5" />}
        title={t("Reports & Journal")}
        subtitle="24 operational, financial & learning analytics reports + balanced accounting export"
        action={
          <div className="flex bg-card border border-border rounded-xl p-1 h-9 items-center">
            <button type="button" onClick={() => setMode("explorer")} className={`px-3 h-7 rounded-lg text-xs font-bold ${mode === "explorer" ? "bg-primary text-primary-fg" : "text-fg-muted"}`}>
              Report Explorer
            </button>
            <button type="button" onClick={() => setMode("journal")} className={`px-3 h-7 rounded-lg text-xs font-bold khmer-safe ${mode === "journal" ? "bg-primary text-primary-fg" : "text-fg-muted"}`}>
              {t("Double-Entry Journal")}
            </button>
          </div>
        }
      />

      {mode === "explorer" ? (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
          <div className="rounded-2xl border border-border bg-card p-3 space-y-1 max-h-[70vh] overflow-y-auto">
            {catalogue.map((r) => (
              <button
                key={r.code}
                type="button"
                onClick={() => setSelected(r.code)}
                className={`w-full text-left px-3 py-2 rounded-xl text-xs transition ${
                  selected === r.code ? "bg-accent text-primary font-bold" : "hover:bg-muted text-fg-muted hover:text-fg"
                }`}
              >
                <div className="font-mono font-semibold">{r.code}</div>
                <div className="truncate">{r.title}</div>
              </button>
            ))}
          </div>

          <div className="lg:col-span-3">
            {report && (
              <Section
                title={`${report.code} — ${report.title}`}
                description={`${report.total_rows} rows · ${report.date_from} to ${report.date_to}`}
                actions={
                  <>
                    <button type="button" onClick={() => downloadFile(`/api/v1/reports/run/${selected}?fmt=xlsx`, `${selected}.xlsx`)} className="h-8 px-3 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
                      <FileSpreadsheet className="w-3.5 h-3.5 text-success" /> {t("Export Excel")}
                    </button>
                    <button type="button" onClick={() => downloadFile(`/api/v1/reports/run/${selected}?fmt=pdf`, `${selected}.pdf`)} className="h-8 px-3 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
                      <Download className="w-3.5 h-3.5 text-danger" /> {t("Export PDF")}
                    </button>
                  </>
                }
                flush
              >
                <div className="overflow-x-auto max-h-[60vh]">
                  <table className="w-full text-xs">
                    <thead>
                      <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                        {report.columns.map((col: string) => <th key={col} className="p-2.5 whitespace-nowrap">{col}</th>)}
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border tabular-nums">
                      {report.rows.map((row: any[], ri: number) => (
                        <tr key={ri}>
                          {row.map((cell: any, ci: number) => <td key={ci} className="p-2.5 whitespace-nowrap">{String(cell)}</td>)}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </Section>
            )}
          </div>
        </div>
      ) : (
        journal && (
          <Section
            title={t("Double-Entry Journal")}
            description={`Total Debit: $${journal.total_debit} · Total Credit: $${journal.total_credit}`}
            actions={<Badge tone={journal.balanced ? "success" : "danger"} dot>{journal.balanced ? t("BALANCED") : "UNBALANCED"}</Badge>}
            flush
          >
            <div className="overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b border-border bg-muted/50 text-left text-fg-muted">
                    <th className="p-3">Date</th>
                    <th className="p-3">Ref</th>
                    <th className="p-3">Account</th>
                    <th className="p-3 text-right">Debit (USD)</th>
                    <th className="p-3 text-right">Credit (USD)</th>
                    <th className="p-3">Memo</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-border tabular-nums">
                  {journal.lines.map((l: any, i: number) => (
                    <tr key={i}>
                      <td className="p-3">{l.date}</td>
                      <td className="p-3 font-mono">{l.ref}</td>
                      <td className="p-3 font-medium">{l.account}</td>
                      <td className="p-3 text-right">{l.debit}</td>
                      <td className="p-3 text-right">{l.credit}</td>
                      <td className="p-3 text-fg-muted">{l.memo}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Section>
        )
      )}
    </div>
  );
}
