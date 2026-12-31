"use client";
import { useEffect, useState } from "react";
import { CreditCard, Download, Plus } from "lucide-react";
import { apiFetch, downloadFile, formatKhr, formatUsd } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { Badge, Modal, PageHeader, Section, Select } from "@/components/ui";
import { TableSkeleton } from "@/components/skeletons";

export default function OrdersPage() {
  const { t } = useAdminAuth();
  const [tab, setTab] = useState<"orders" | "proofs" | "refunds" | "coupons">("orders");
  const [orders, setOrders] = useState<any[] | null>(null);
  const [proofs, setProofs] = useState<any[]>([]);
  const [refunds, setRefunds] = useState<any[]>([]);
  const [coupons, setCoupons] = useState<any[]>([]);
  const [couponOpen, setCouponOpen] = useState(false);
  const [cForm, setCForm] = useState({ code: "", discount_type: "percent", discount_value: "10", max_uses: "100" });
  const [refundOpen, setRefundOpen] = useState(false);
  const [rForm, setRForm] = useState({ order_id: "", amount_usd: "0", reason: "", revoke_enrollment: true });
  const [msg, setMsg] = useState("");

  const load = () =>
    Promise.all([
      apiFetch("/api/v1/orders"),
      apiFetch("/api/v1/payments/bank-proofs"),
      apiFetch("/api/v1/payments/refunds").catch(() => []),
      apiFetch("/api/v1/coupons"),
    ]).then(([o, p, r, c]) => {
      setOrders(o);
      setProofs(p);
      setRefunds(r || []);
      setCoupons(c);
      const firstPaid = o.find((x: any) => x.status === "paid");
      if (firstPaid && !rForm.order_id) {
        setRForm((f) => ({ ...f, order_id: firstPaid.id, amount_usd: firstPaid.amount_usd }));
      }
    });

  useEffect(() => { load(); }, []);

  const sandboxConfirm = async (orderId: string) => {
    try {
      await apiFetch(`/api/v1/payments/khqr/${orderId}/sandbox-confirm`, { method: "POST" });
      setMsg("Order confirmed & enrollment unlocked!"); await load();
    } catch (e: any) { setMsg(e.message); }
  };

  const approveProof = async (proofId: string) => {
    await apiFetch(`/api/v1/payments/bank-proofs/${proofId}/approve`, { method: "POST" });
    setMsg("Bank proof approved & enrollment unlocked!"); await load();
  };

  const rejectProof = async (proofId: string) => {
    await apiFetch(`/api/v1/payments/bank-proofs/${proofId}/reject`, { method: "POST", body: JSON.stringify({ reason: "Slip mismatch" }) });
    setMsg("Bank proof rejected."); await load();
  };

  const createCoupon = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/v1/coupons", {
        method: "POST",
        body: JSON.stringify({
          code: cForm.code.trim().toUpperCase(),
          discount_type: cForm.discount_type,
          discount_value: Number(cForm.discount_value),
          max_uses: cForm.max_uses ? Number(cForm.max_uses) : null,
          is_active: true,
        }),
      });
      setCouponOpen(false);
      setCForm({ code: "", discount_type: "percent", discount_value: "10", max_uses: "100" });
      setMsg("Coupon created!");
      await load();
    } catch (ex: any) { setMsg(ex.message); }
  };

  const toggleCoupon = async (c: any) => {
    await apiFetch(`/api/v1/coupons/${c.id}`, {
      method: "PATCH",
      body: JSON.stringify({ is_active: !c.is_active }),
    });
    await load();
  };

  const createRefund = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await apiFetch("/api/v1/payments/refunds", {
        method: "POST",
        body: JSON.stringify({
          order_id: rForm.order_id,
          amount_usd: Number(rForm.amount_usd),
          reason: rForm.reason.trim() || "Student refund request",
          revoke_enrollment: rForm.revoke_enrollment,
        }),
      });
      setRefundOpen(false);
      setMsg("Refund draft created!");
      await load();
    } catch (ex: any) { setMsg(ex.message); }
  };

  const processRefund = async (id: string) => {
    try {
      await apiFetch(`/api/v1/payments/refunds/${id}/process`, { method: "POST" });
      setMsg("Refund processed!");
      await load();
    } catch (ex: any) { setMsg(ex.message); }
  };

  if (!orders) return <TableSkeleton />;
  const paidOrders = orders.filter((o) => o.status === "paid");

  return (
    <div className="space-y-5">
      <PageHeader
        icon={<CreditCard className="w-5 h-5" />}
        title={t("Orders & Payments")}
        subtitle="Bakong KHQR orders, bank transfer proofs, refunds & promotional coupons"
        action={
          tab === "coupons" ? (
            <button type="button" onClick={() => setCouponOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
              <Plus className="w-4 h-4" /> {t("New Coupon")}
            </button>
          ) : tab === "refunds" ? (
            <button type="button" onClick={() => setRefundOpen(true)} className="h-9 px-4 rounded-xl bg-primary text-primary-fg text-xs font-semibold inline-flex items-center gap-1 khmer-safe">
              <Plus className="w-4 h-4" /> {t("New Refund")}
            </button>
          ) : undefined
        }
      />
      {msg && <div className="rounded-xl bg-info-soft text-info px-4 py-2 text-xs font-medium">{msg}</div>}

      <div className="flex flex-wrap gap-1 bg-muted p-1 rounded-xl w-fit">
        {([
          ["orders", `Orders (${orders.length})`],
          ["proofs", `Bank Proofs (${proofs.length})`],
          ["refunds", `Refunds (${refunds.length})`],
          ["coupons", `Coupons (${coupons.length})`],
        ] as const).map(([k, label]) => (
          <button key={k} type="button" onClick={() => setTab(k)} className={`px-4 py-1.5 rounded-lg text-xs font-semibold ${tab === k ? "bg-card shadow text-primary" : "text-fg-muted"}`}>
            {label}
          </button>
        ))}
      </div>

      {tab === "orders" && (
        <Section title={t("Bakong KHQR & Academy Orders")} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Order No.")}</th>
                  <th className="p-3 khmer-safe">{t("Student")}</th>
                  <th className="p-3 khmer-safe">{t("Course")}</th>
                  <th className="p-3 khmer-safe">{t("Method")}</th>
                  <th className="p-3 text-right">{t("USD")}</th>
                  <th className="p-3 text-right">{t("KHR")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {orders.map((o) => (
                  <tr key={o.id}>
                    <td className="p-3 font-mono text-xs">{o.doc_no}</td>
                    <td className="p-3">{o.student_name}</td>
                    <td className="p-3 text-xs max-w-[200px] truncate">{o.course_title}</td>
                    <td className="p-3 uppercase text-xs">{o.payment_method}</td>
                    <td className="p-3 text-right font-semibold">{formatUsd(o.amount_usd)}</td>
                    <td className="p-3 text-right text-xs text-fg-muted">{formatKhr(o.amount_khr)}</td>
                    <td className="p-3"><Badge tone={o.status === "paid" ? "success" : o.status === "pending" ? "warning" : "danger"}>{o.status}</Badge></td>
                    <td className="p-3 text-right space-x-1.5 whitespace-nowrap">
                      <button type="button" onClick={() => downloadFile(`/api/v1/orders/${o.id}/pdf`, `${o.doc_no}.pdf`)} className="h-7 px-2 rounded-lg border border-border hover:bg-muted text-xs font-semibold inline-flex items-center gap-1">
                        <Download className="w-3 h-3" /> PDF
                      </button>
                      {o.status === "pending" && (
                        <button type="button" onClick={() => sandboxConfirm(o.id)} className="h-7 px-2.5 rounded-lg bg-success text-white text-xs font-semibold">
                          Sandbox Confirm
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "proofs" && (
        <Section title={t("Manual Bank Transfer Proofs")} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Proof No.")}</th>
                  <th className="p-3 khmer-safe">{t("Student")}</th>
                  <th className="p-3 khmer-safe">{t("Bank / Ref")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Amount")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {proofs.map((p) => (
                  <tr key={p.id}>
                    <td className="p-3 font-mono text-xs">{p.doc_no}</td>
                    <td className="p-3">{p.student_name}</td>
                    <td className="p-3 text-xs">{p.bank_name} · {p.transfer_ref}</td>
                    <td className="p-3 text-right">{p.transfer_amount} {p.transfer_currency}</td>
                    <td className="p-3"><Badge tone={p.status === "approved" ? "success" : p.status === "pending" ? "warning" : "danger"}>{p.status}</Badge></td>
                    <td className="p-3 text-right space-x-1.5">
                      {p.status === "pending" && (
                        <>
                          <button type="button" onClick={() => approveProof(p.id)} className="h-7 px-2.5 rounded-lg bg-success text-white text-xs font-semibold khmer-safe">{t("Approve")}</button>
                          <button type="button" onClick={() => rejectProof(p.id)} className="h-7 px-2.5 rounded-lg bg-danger text-white text-xs font-semibold khmer-safe">{t("Reject")}</button>
                        </>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "refunds" && (
        <Section title={t("Refunds")} flush>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                  <th className="p-3 khmer-safe">{t("Refund No.")}</th>
                  <th className="p-3 text-right">{t("USD")}</th>
                  <th className="p-3 text-right">{t("KHR")}</th>
                  <th className="p-3 khmer-safe">{t("Reason")}</th>
                  <th className="p-3 khmer-safe">{t("Revoke Enr.")}</th>
                  <th className="p-3 khmer-safe">{t("Status")}</th>
                  <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border tabular-nums">
                {refunds.map((r) => (
                  <tr key={r.id}>
                    <td className="p-3 font-mono text-xs">{r.doc_no}</td>
                    <td className="p-3 text-right font-semibold">{formatUsd(r.amount_usd)}</td>
                    <td className="p-3 text-right text-xs text-fg-muted">{formatKhr(r.amount_khr)}</td>
                    <td className="p-3 text-xs">{r.reason}</td>
                    <td className="p-3 text-xs">{r.revoke_enrollment ? "Yes" : "No"}</td>
                    <td className="p-3"><Badge tone={r.status === "processed" ? "success" : "warning"}>{r.status}</Badge></td>
                    <td className="p-3 text-right">
                      {r.status !== "processed" && (
                        <button type="button" onClick={() => processRefund(r.id)} className="h-7 px-2.5 rounded-lg bg-primary text-primary-fg text-xs font-semibold">
                          Process Refund
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Section>
      )}

      {tab === "coupons" && (
        <Section title={t("Promotional Coupons")} flush>
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border bg-muted/50 text-left text-xs text-fg-muted">
                <th className="p-3 khmer-safe">{t("Code")}</th>
                <th className="p-3 khmer-safe">{t("Type")}</th>
                <th className="p-3 text-right khmer-safe">{t("Value")}</th>
                <th className="p-3 text-right khmer-safe">{t("Used / Max")}</th>
                <th className="p-3 khmer-safe">{t("Active")}</th>
                <th className="p-3 text-right khmer-safe">{t("Actions")}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border tabular-nums">
              {coupons.map((c) => (
                <tr key={c.id}>
                  <td className="p-3 font-mono font-bold text-primary">{c.code}</td>
                  <td className="p-3 text-xs">{c.discount_type}</td>
                  <td className="p-3 text-right font-semibold">{c.discount_value}</td>
                  <td className="p-3 text-right">{c.used_count} / {c.max_uses ?? "∞"}</td>
                  <td className="p-3"><Badge tone={c.is_active ? "success" : "neutral"}>{c.is_active ? "Yes" : "No"}</Badge></td>
                  <td className="p-3 text-right">
                    <button type="button" onClick={() => toggleCoupon(c)} className="h-7 px-2.5 rounded-lg border border-border hover:bg-muted text-xs font-semibold">
                      {c.is_active ? "Deactivate" : "Activate"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>
      )}

      <Modal open={couponOpen} onClose={() => setCouponOpen(false)} title={t("New Coupon")}>
        <form onSubmit={createCoupon} className="space-y-3">
          <input required placeholder={t("COUPON2026")} value={cForm.code} onChange={(e) => setCForm({ ...cForm, code: e.target.value.toUpperCase() })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm font-mono" />
          <div className="flex gap-2">
            <Select value={cForm.discount_type} onChange={(v) => setCForm({ ...cForm, discount_type: v })} options={[{ value: "percent", label: "Percent (%)" }, { value: "fixed_usd", label: "Fixed USD ($)" }]} />
            <input required type="number" step="0.01" value={cForm.discount_value} onChange={(e) => setCForm({ ...cForm, discount_value: e.target.value })} placeholder={t("Value")} className="h-9 px-3 rounded-lg border border-border bg-bg text-sm w-28" />
          </div>
          <input type="number" placeholder={t("Max uses")} value={cForm.max_uses} onChange={(e) => setCForm({ ...cForm, max_uses: e.target.value })} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </form>
      </Modal>

      <Modal open={refundOpen} onClose={() => setRefundOpen(false)} title={t("New Refund")}>
        <form onSubmit={createRefund} className="space-y-3">
          <Select
            value={rForm.order_id}
            onChange={(v) => {
              const found = paidOrders.find((o) => o.id === v);
              setRForm({ ...rForm, order_id: v, amount_usd: found?.amount_usd || "0" });
            }}
            options={paidOrders.map((o) => ({ value: o.id, label: `${o.doc_no} — $${o.amount_usd} (${o.student_name})` }))}
          />
          <input required type="number" step="0.01" value={rForm.amount_usd} onChange={(e) => setRForm({ ...rForm, amount_usd: e.target.value })} placeholder={t("Amount (USD)")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <input required value={rForm.reason} onChange={(e) => setRForm({ ...rForm, reason: e.target.value })} placeholder={t("Refund reason")} className="w-full h-9 px-3 rounded-lg border border-border bg-bg text-sm" />
          <button type="button" onClick={() => setRForm({ ...rForm, revoke_enrollment: !rForm.revoke_enrollment })} className={`w-full h-9 rounded-lg border text-xs font-semibold ${rForm.revoke_enrollment ? "border-warning/40 bg-warning-soft text-warning" : "border-border bg-muted"}`}>
            Revoke Enrollment: {rForm.revoke_enrollment ? "YES" : "NO"}
          </button>
          <button type="submit" className="w-full h-10 rounded-xl bg-primary text-primary-fg font-semibold text-sm khmer-safe">{t("Save")}</button>
        </form>
      </Modal>
    </div>
  );
}
