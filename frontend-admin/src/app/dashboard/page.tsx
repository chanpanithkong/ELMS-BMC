"use client";
import { useEffect, useState } from "react";
import { LayoutDashboard, Users, BookOpen, DollarSign, Award, TrendingUp, AlertCircle } from "lucide-react";
import { apiFetch, formatKhr, formatUsd } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, PageHeader, Section, StatCard } from "@/components/ui";
import { MixDonut, TrendChart } from "@/components/charts";
import { DashboardSkeleton } from "@/components/skeletons";

export default function DashboardPage() {
  const { t } = useAdminAuth();
  const [period, setPeriod] = useState<"TODAY" | "7D" | "MTD" | "YTD">("YTD");
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    apiFetch(`/api/v1/dashboard/summary?period=${period}`).then(setData);
  }, [period]);

  if (!data) return <DashboardSkeleton />;

  const k = data.kpis;
  return (
    <div className="space-y-6">
      <PageHeader
        icon={<LayoutDashboard className="w-5 h-5" />}
        title={t("Dashboard")}
        subtitle="Executive overview of students, enrollments, Bakong KHQR revenue & certificates"
        action={
          <div className="flex bg-card border border-border rounded-xl p-1 h-9 items-center">
            {(["TODAY", "7D", "MTD", "YTD"] as const).map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => setPeriod(p)}
                className={`px-3 h-7 rounded-lg text-xs font-bold transition ${
                  period === p ? "bg-primary text-primary-fg" : "text-fg-muted hover:text-fg"
                }`}
              >
                {p}
              </button>
            ))}
          </div>
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        <StatCard label={t("Total Students")} value={k.total_students} icon={<Users className="w-4 h-4" />} tone="info" />
        <StatCard label={t("Active Enrollments")} value={k.active_enrollments} icon={<BookOpen className="w-4 h-4" />} tone="info" />
        <StatCard label={t("Revenue (USD)")} value={formatUsd(k.revenue_usd)} subvalue={formatKhr(k.revenue_khr)} icon={<DollarSign className="w-4 h-4" />} tone="success" />
        <StatCard label={t("Completion Rate")} value={`${k.completion_rate_pct}%`} icon={<TrendingUp className="w-4 h-4" />} tone="success" />
        <StatCard label={t("Issued Certificates")} value={k.certificates_issued} subvalue={k.pending_bank_proofs ? `${k.pending_bank_proofs} pending proofs` : "All proofs reviewed"} icon={k.pending_bank_proofs ? <AlertCircle className="w-4 h-4" /> : <Award className="w-4 h-4" />} tone={k.pending_bank_proofs ? "warning" : "success"} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        <div className="lg:col-span-2">
          <Section title="Revenue Trend (USD)" description={`Period: ${data.period} · Rate $1 = ៛${data.exchange_rate_khr}`}>
            <TrendChart data={data.trend || []} />
          </Section>
        </div>
        <Section title="Payment Method Mix" description="Confirmed paid orders">
          <MixDonut data={data.payment_mix || []} />
        </Section>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <Section title="Top Courses" flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3">Course</th>
                  <th className="p-3 text-right">Enrolled</th>
                  <th className="p-3 text-right">Price</th>
                  <th className="p-3 text-right">Rating</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {(data.top_courses || []).map((c: any) => (
                  <tr key={c.id}>
                    <td className="p-3 font-medium">{c.title_en}</td>
                    <td className="p-3 text-right">{c.enrolled_count}</td>
                    <td className="p-3 text-right">{Number(c.price_usd) === 0 ? "Free" : formatUsd(c.price_usd)}</td>
                    <td className="p-3 text-right">★ {c.avg_rating}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>

        <Section title="Recent Orders" flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3">Order No.</th>
                  <th className="p-3">Student</th>
                  <th className="p-3 text-right">USD</th>
                  <th className="p-3">{t("Status")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {(data.recent_orders || []).map((o: any) => (
                  <tr key={o.id}>
                    <td className="p-3 font-mono text-xs">{o.doc_no}</td>
                    <td className="p-3">{o.student_name}</td>
                    <td className="p-3 text-right font-semibold">{formatUsd(o.amount_usd)}</td>
                    <td className="p-3"><Badge tone={o.status === "paid" ? "success" : o.status === "pending" ? "warning" : "danger"}>{o.status}</Badge></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      </div>
    </div>
  );
}
