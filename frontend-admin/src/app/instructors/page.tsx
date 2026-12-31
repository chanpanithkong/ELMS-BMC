"use client";
import { useEffect, useState } from "react";
import { Briefcase, Calculator } from "lucide-react";
import { apiFetch, formatKhr, formatUsd } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function InstructorsPage() {
  const { t } = useAdminAuth();
  const [instructors, setInstructors] = useState<any[] | null>(null);
  const [payouts, setPayouts] = useState<any[]>([]);
  const [periodYm, setPeriodYm] = useState(() => new Date().toISOString().slice(0, 7));
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/instructors"),
      apiFetch("/api/v1/instructors/payouts"),
    ]).then(([ins, pay]) => {
      setInstructors(ins || []);
      setPayouts(pay || []);
    });

  useEffect(() => { load(); }, []);

  const calculate = async () => {
    try {
      const res = await apiFetch("/api/v1/instructors/payouts/calculate", {
        method: "POST",
        body: JSON.stringify({ period_ym: periodYm }),
      });
      setMsg(`Calculated ${res.payouts?.length || 0} payout(s) for ${periodYm}`);
      await load();
    } catch (e: any) { setMsg(e.message); }
  };

  const approve = async (id: string) => {
    await apiFetch(`/api/v1/instructors/payouts/${id}/approve`, { method: "POST" });
    setMsg("Payout approved!");
    await load();
  };

  const markPaid = async (id: string) => {
    await apiFetch(`/api/v1/instructors/payouts/${id}/pay`, {
      method: "POST",
      body: JSON.stringify({ payment_ref: `PAY-BANK-${Date.now().toString().slice(-6)}` }),
    });
    setMsg("Payout marked as paid!");
    await load();
  };

  if (!instructors) return <TableSkeleton />;

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<Briefcase className="w-5 h-5" />}
        title={t("Instructors & Payouts")}
        subtitle="Faculty directory, revenue share splits & monthly payout settlement"
        action={
          <div className="flex items-center gap-2">
            <input type="month" value={periodYm} onChange={(e) => setPeriodYm(e.target.value)} className="h-9 px-3 rounded-xl border border-border bg-card text-xs font-mono" />
            <button type="button" onClick={calculate} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1.5 whitespace-nowrap">
              <Calculator className="w-4 h-4" /> Calculate Payouts
            </button>
          </div>
        }
      />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <Section title={`Instructors (${instructors.length})`} flush>
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
              <th className="p-3 khmer-safe">{t("Instructor")}</th>
              <th className="p-3 khmer-safe">{t("Email")}</th>
              <th className="p-3 khmer-safe">{t("Headline")}</th>
              <th className="p-3 text-right khmer-safe">{t("Revenue Share")}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {instructors.map((i) => (
              <tr key={i.id}>
                <td className="p-3 font-semibold">{i.full_name}</td>
                <td className="p-3 text-xs text-fg-muted">{i.email}</td>
                <td className="p-3 text-xs">{i.headline_en || "—"}</td>
                <td className="p-3 text-right font-bold tabular-nums text-primary">{i.revenue_share_pct}%</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Section>

      <Section title={`Monthly Payout Ledger (${payouts.length})`} flush>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                <th className="p-3 khmer-safe">{t("Payout No.")}</th>
                <th className="p-3 khmer-safe">{t("Instructor")}</th>
                <th className="p-3 khmer-safe">{t("Period")}</th>
                <th className="p-3 text-right khmer-safe">{t("Gross Sales")}</th>
                <th className="p-3 text-right khmer-safe">{t("Payout (USD)")}</th>
                <th className="p-3 text-right khmer-safe">{t("Payout (KHR)")}</th>
                <th className="p-3 khmer-safe">{t("Status")}</th>
                <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {payouts.length === 0 ? (
                <tr><td colSpan={8} className="p-6 text-center text-xs text-fg-muted">Click Calculate Payouts to generate a monthly statement.</td></tr>
              ) : payouts.map((p) => (
                <tr key={p.id}>
                  <td className="p-3 font-mono text-xs">{p.doc_no}</td>
                  <td className="p-3 font-medium">{p.instructor_name}</td>
                  <td className="p-3 text-xs">{p.period_start} → {p.period_end}</td>
                  <td className="p-3 text-right">{formatUsd(p.gross_sales_usd)}</td>
                  <td className="p-3 text-right font-bold text-success">{formatUsd(p.payout_amount_usd)}</td>
                  <td className="p-3 text-right text-xs text-fg-muted">{formatKhr(p.payout_amount_khr)}</td>
                  <td className="p-3"><Badge tone={p.status === "paid" ? "success" : p.status === "approved" ? "info" : "warning"}>{p.status}</Badge></td>
                  <td className="p-3 text-right space-x-1.5 whitespace-nowrap">
                    {p.status === "draft" && (
                      <button type="button" onClick={() => approve(p.id)} className="h-7 px-2.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold khmer-safe">{t("Approve")}</button>
                    )}
                    {(p.status === "draft" || p.status === "approved") && (
                      <button type="button" onClick={() => markPaid(p.id)} className="h-7 px-2.5 rounded-lg bg-success text-white text-xs font-semibold">Mark Paid</button>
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
