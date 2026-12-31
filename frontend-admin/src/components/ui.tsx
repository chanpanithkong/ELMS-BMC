"use client";
import React, { useEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";
import { ChevronDown, Check, X } from "lucide-react";

export function Badge({
  children,
  tone = "info",
  dot = false,
}: {
  children: React.ReactNode;
  tone?: "success" | "warning" | "danger" | "info" | "neutral";
  dot?: boolean;
}) {
  const styles: Record<string, string> = {
    success: "border-success/25 bg-success-soft text-success",
    warning: "border-warning/30 bg-warning-soft text-warning",
    danger: "border-danger/25 bg-danger-soft text-danger",
    info: "border-info/25 bg-info-soft text-info",
    neutral: "border-border bg-muted text-fg-muted",
  };
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap shrink-0 khmer-safe ${styles[tone]}`}>
      {dot && <span className="h-1.5 w-1.5 rounded-full bg-current" />}
      {children}
    </span>
  );
}

export function PageHeader({
  icon,
  title,
  subtitle,
  action,
}: {
  icon?: React.ReactNode;
  title: string;
  subtitle?: string;
  action?: React.ReactNode;
}) {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 mb-6">
      <div className="flex items-center gap-3 min-w-0">
        {icon && <div className="h-10 w-10 rounded-xl bg-accent text-primary flex items-center justify-center shrink-0">{icon}</div>}
        <div className="min-w-0">
          <h1 className="text-xl md:text-2xl font-bold truncate khmer-safe">{title}</h1>
          {subtitle && <p className="text-xs text-fg-muted truncate khmer-safe">{subtitle}</p>}
        </div>
      </div>
      {action && <div className="flex items-center gap-2 shrink-0 flex-wrap">{action}</div>}
    </div>
  );
}

export function StatCard({
  label,
  value,
  subvalue,
  icon,
  tone = "info",
}: {
  label: string;
  value: string | number;
  subvalue?: string;
  icon?: React.ReactNode;
  tone?: "success" | "warning" | "danger" | "info";
}) {
  const iconColors: Record<string, string> = {
    success: "bg-success-soft text-success",
    warning: "bg-warning-soft text-warning",
    danger: "bg-danger-soft text-danger",
    info: "bg-info-soft text-info",
  };
  return (
    <div className="rounded-2xl border border-border bg-card p-4 flex flex-col justify-between gap-2 shadow-sm">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs font-medium text-fg-muted khmer-safe">{label}</span>
        {icon && <span className={`h-8 w-8 rounded-lg flex items-center justify-center shrink-0 ${iconColors[tone]}`}>{icon}</span>}
      </div>
      <div className="text-2xl font-extrabold tabular-nums">{value}</div>
      {subvalue && <div className="text-xs text-fg-muted tabular-nums">{subvalue}</div>}
    </div>
  );
}

export function Section({
  title,
  description,
  actions,
  flush = false,
  children,
}: {
  title: string;
  description?: string;
  actions?: React.ReactNode;
  flush?: boolean;
  children: React.ReactNode;
}) {
  return (
    <div className="rounded-2xl border border-border bg-card shadow-sm overflow-hidden">
      <div className="px-5 py-3.5 border-b border-border flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-bold khmer-safe">{title}</h2>
          {description && <p className="text-xs text-fg-muted khmer-safe">{description}</p>}
        </div>
        {actions && <div className="flex items-center gap-2">{actions}</div>}
      </div>
      <div className={flush ? "" : "p-5"}>{children}</div>
    </div>
  );
}

export function Tooltip({ text, children }: { text: string; children: React.ReactNode }) {
  const [show, setShow] = useState(false);
  const [pos, setPos] = useState({ top: 0, left: 0 });
  const ref = useRef<HTMLSpanElement>(null);

  return (
    <span
      ref={ref}
      className="inline-flex"
      onMouseEnter={() => {
        if (!ref.current) return;
        const r = ref.current.getBoundingClientRect();
        setPos({ top: r.top - 34, left: r.left + r.width / 2 });
        setShow(true);
      }}
      onMouseLeave={() => setShow(false)}
    >
      {children}
      {show &&
        typeof document !== "undefined" &&
        createPortal(
          <div
            style={{ top: Math.max(8, pos.top), left: pos.left }}
            className="fixed -translate-x-1/2 z-[140] pointer-events-none px-2.5 py-1 rounded-md bg-slate-900 text-white text-xs shadow-lg whitespace-nowrap"
          >
            {text}
          </div>,
          document.body
        )}
    </span>
  );
}

export function Select({
  value,
  onChange,
  options,
  placeholder = "Select...",
}: {
  value: string;
  onChange: (v: string) => void;
  options: { value: string; label: string }[];
  placeholder?: string;
}) {
  const [open, setOpen] = useState(false);
  const [pos, setPos] = useState({ top: 0, left: 0, width: 160 });
  const btnRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!open || !btnRef.current) return;
    const r = btnRef.current.getBoundingClientRect();
    setPos({ top: r.bottom + 4, left: r.left, width: Math.max(r.width, 160) });
    const onDoc = (e: MouseEvent) => { if (btnRef.current && !btnRef.current.contains(e.target as Node)) setOpen(false); };
    const onEsc = (e: KeyboardEvent) => { if (e.key === "Escape") setOpen(false); };
    document.addEventListener("mousedown", onDoc);
    document.addEventListener("keydown", onEsc, true);
    return () => { document.removeEventListener("mousedown", onDoc); document.removeEventListener("keydown", onEsc, true); };
  }, [open]);

  const cur = options.find((o) => o.value === value);

  return (
    <>
      <button ref={btnRef} type="button" onClick={() => setOpen((o) => !o)} className="h-9 px-3 rounded-lg border border-border bg-card hover:bg-muted inline-flex items-center justify-between gap-2 text-sm whitespace-nowrap shrink-0">
        <span className="truncate khmer-safe">{cur ? cur.label : placeholder}</span>
        <ChevronDown className="w-3.5 h-3.5 text-fg-muted shrink-0" />
      </button>
      {open &&
        typeof document !== "undefined" &&
        createPortal(
          <div style={{ top: pos.top, left: pos.left, minWidth: pos.width }} className="fixed z-[130] rounded-xl border border-border bg-card shadow-xl py-1 max-h-64 overflow-auto">
            {options.map((opt) => (
              <button
                key={opt.value}
                type="button"
                onMouseDown={(e) => { e.preventDefault(); onChange(opt.value); setOpen(false); }}
                className={`w-full flex items-center justify-between gap-2 px-3 py-2 text-sm text-left hover:bg-muted ${opt.value === value ? "text-primary font-semibold bg-accent/40" : ""}`}
              >
                <span>{opt.label}</span>
                {opt.value === value && <Check className="w-3.5 h-3.5 shrink-0" />}
              </button>
            ))}
          </div>,
          document.body
        )}
    </>
  );
}

export function Modal({ open, onClose, title, children, maxWidth = "max-w-lg" }: { open: boolean; onClose: () => void; title: string; children: React.ReactNode; maxWidth?: string }) {
  if (!open || typeof document === "undefined") return null;
  return createPortal(
    <div className="fixed inset-0 z-[120] flex items-center justify-center bg-black/50 backdrop-blur-sm p-4" onClick={onClose}>
      <div className={`w-full ${maxWidth} rounded-2xl border border-border bg-card shadow-2xl overflow-hidden max-h-[90vh] flex flex-col`} onClick={(e) => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-3.5 border-b border-border">
          <h3 className="text-base font-semibold khmer-safe">{title}</h3>
          <button type="button" onClick={onClose} className="p-1.5 rounded-lg hover:bg-muted" aria-label="Close"><X className="w-4 h-4" /></button>
        </div>
        <div className="p-5 overflow-y-auto">{children}</div>
      </div>
    </div>,
    document.body
  );
}
