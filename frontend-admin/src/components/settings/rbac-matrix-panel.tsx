"use client";
import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { Badge, Tooltip } from "@/components/ui";

const TIER = (acts: string) => {
  if (!acts) return { code: "—", cls: "bg-muted text-fg-muted" };
  if (acts.includes("M") || acts.length >= 6) return { code: "M", cls: "bg-danger-soft text-danger" };
  if (acts.includes("A") || acts.includes("P")) return { code: "A", cls: "bg-warning-soft text-warning" };
  if (acts.includes("C") || acts.includes("U") || acts.includes("D")) return { code: "W", cls: "bg-info-soft text-info" };
  return { code: "V", cls: "bg-success-soft text-success" };
};

export function RbacMatrixPanel() {
  const [data, setData] = useState<any>(null);
  const [view, setView] = useState<"grid" | "editor" | "directory">("grid");
  const [selectedRole, setSelectedRole] = useState("AD");
  const [msg, setMsg] = useState("");

  const load = () => apiFetch("/api/v1/rbac/matrix").then(setData);
  useEffect(() => { load(); }, []);

  const toggleAction = async (roleCode: string, modCode: string, act: string) => {
    const cur: string = data.matrix?.[roleCode]?.[modCode] || "";
    const next = cur.includes(act) ? cur.replace(act, "") : (cur + act).split("").sort().join("");
    await apiFetch("/api/v1/rbac/matrix", {
      method: "PUT",
      body: JSON.stringify({ role_code: roleCode, module_code: modCode, actions: next }),
    });
    setMsg(`Updated ${roleCode} / ${modCode} → ${next || "none"}`);
    await load();
  };

  if (!data) return <div className="skeleton-shimmer h-64 rounded-2xl" />;

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex gap-1 bg-muted p-1 rounded-xl">
          {(["grid", "editor", "directory"] as const).map((v) => (
            <button
              key={v}
              type="button"
              onClick={() => setView(v)}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-semibold capitalize transition ${
                view === v ? "bg-card shadow text-primary" : "text-fg-muted hover:text-fg"
              }`}
            >
              {v === "grid" ? "Cross-Role Matrix" : v === "editor" ? "Role Editor" : "Role Directory"}
            </button>
          ))}
        </div>
        {msg && <span className="text-xs text-success font-medium">{msg}</span>}
      </div>

      {view === "grid" && (
        <div className="rounded-2xl border border-border bg-card overflow-x-auto">
          <table className="w-full text-xs">
            <thead>
              <tr className="border-b border-border bg-muted/60">
                <th className="p-3 text-left font-semibold sticky left-0 bg-muted/60">Module</th>
                {data.roles.map((r: any) => (
                  <th key={r.code} className="p-3 text-center font-semibold whitespace-nowrap">{r.code}</th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-border">
              {data.modules.map((m: any) => (
                <tr key={m.code} className="hover:bg-muted/30">
                  <td className="p-2.5 font-medium sticky left-0 bg-card whitespace-nowrap">{m.name}</td>
                  {data.roles.map((r: any) => {
                    const acts = data.matrix?.[r.code]?.[m.code] || "";
                    const t = TIER(acts);
                    return (
                      <td key={r.code} className="p-2 text-center">
                        <Tooltip text={`${r.name}: ${acts || "No access"}`}>
                          <span className={`inline-flex items-center justify-center w-7 h-7 rounded-lg font-bold ${t.cls}`}>
                            {t.code}
                          </span>
                        </Tooltip>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {view === "editor" && (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-4">
          <div className="space-y-1.5">
            {data.roles.map((r: any) => {
              const count = Object.values(data.matrix?.[r.code] || {}).filter(Boolean).length;
              return (
                <button
                  key={r.code}
                  type="button"
                  onClick={() => setSelectedRole(r.code)}
                  className={`w-full text-left p-3 rounded-xl border transition ${
                    selectedRole === r.code ? "border-primary bg-accent/40" : "border-border bg-card hover:bg-muted"
                  }`}
                >
                  <div className="flex justify-between text-sm font-semibold">
                    <span>{r.name}</span>
                    <Badge tone="neutral">{r.code}</Badge>
                  </div>
                  <div className="h-1.5 rounded-full bg-muted mt-2 overflow-hidden">
                    <div className="h-full bg-primary" style={{ width: `${Math.round((count / data.modules.length) * 100)}%` }} />
                  </div>
                </button>
              );
            })}
          </div>
          <div className="lg:col-span-3 rounded-2xl border border-border bg-card overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-border bg-muted/60">
                  <th className="p-3 text-left">Module</th>
                  {data.actions.map((a: any) => (
                    <th key={a.code} className="p-2 text-center" title={a.label}>{a.code}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {data.modules.map((m: any) => {
                  const cur: string = data.matrix?.[selectedRole]?.[m.code] || "";
                  return (
                    <tr key={m.code}>
                      <td className="p-2.5 font-medium whitespace-nowrap">{m.name}</td>
                      {data.actions.map((a: any) => {
                        const on = cur.includes(a.code);
                        return (
                          <td key={a.code} className="p-1.5 text-center">
                            <button
                              type="button"
                              onClick={() => toggleAction(selectedRole, m.code, a.code)}
                              className={`w-7 h-7 rounded-lg font-bold border transition ${
                                on ? "bg-primary text-primary-fg border-primary" : "bg-muted/50 text-fg-muted border-border hover:bg-muted"
                              }`}
                            >
                              {a.code}
                            </button>
                          </td>
                        );
                      })}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {view === "directory" && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {data.roles.map((r: any) => {
            const count = Object.values(data.matrix?.[r.code] || {}).filter(Boolean).length;
            const pct = Math.round((count / data.modules.length) * 100);
            return (
              <div key={r.code} className="rounded-2xl border border-border bg-card p-5 space-y-2.5">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-sm">{r.name}</span>
                  <Badge tone="info">{r.code}</Badge>
                </div>
                <p className="text-xs text-fg-muted">{r.description}</p>
                <div className="space-y-1">
                  <div className="flex justify-between text-[11px] tabular-nums text-fg-muted">
                    <span>Coverage</span>
                    <span>{count}/{data.modules.length} modules ({pct}%)</span>
                  </div>
                  <div className="h-2 rounded-full bg-muted overflow-hidden">
                    <div className="h-full bg-primary" style={{ width: `${pct}%` }} />
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
