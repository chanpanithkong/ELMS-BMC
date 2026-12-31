"use client";
import { useEffect, useRef, useState } from "react";
import { ChevronDown } from "lucide-react";
import { Locale } from "@/lib/i18n";

function UkFlag() {
  return (
    <svg viewBox="0 0 60 30" className="w-5 h-3.5 rounded-[2px] shrink-0" aria-hidden="true">
      <clipPath id="uk-clip"><path d="M0,0 v30 h60 v-30 z" /></clipPath>
      <g clipPath="url(#uk-clip)">
        <path d="M0,0 v30 h60 v-30 z" fill="#012169" />
        <path d="M0,0 L60,30 M60,0 L0,30" stroke="#fff" strokeWidth="6" />
        <path d="M0,0 L60,30 M60,0 L0,30" stroke="#C8102E" strokeWidth="4" />
        <path d="M30,0 v30 M0,15 h60" stroke="#fff" strokeWidth="10" />
        <path d="M30,0 v30 M0,15 h60" stroke="#C8102E" strokeWidth="6" />
      </g>
    </svg>
  );
}

function CambodiaFlag() {
  return (
    <svg viewBox="0 0 60 40" className="w-5 h-3.5 rounded-[2px] shrink-0" aria-hidden="true">
      <rect width="60" height="40" fill="#032EA1" />
      <rect y="10" width="60" height="20" fill="#E00025" />
      <g fill="#FFFFFF">
        <rect x="19" y="22" width="22" height="5" />
        <rect x="22" y="18" width="16" height="4" />
        <rect x="28" y="13" width="4" height="5" />
        <rect x="21" y="15" width="3" height="3" />
        <rect x="36" y="15" width="3" height="3" />
      </g>
    </svg>
  );
}

export function LanguageSwitcher({
  locale,
  onChange,
}: {
  locale: Locale;
  onChange: (l: Locale) => void;
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const onDoc = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") setOpen(false);
    };
    document.addEventListener("mousedown", onDoc);
    document.addEventListener("keydown", onKey, true);
    return () => {
      document.removeEventListener("mousedown", onDoc);
      document.removeEventListener("keydown", onKey, true);
    };
  }, []);

  return (
    <div ref={ref} className="relative">
      <button
        type="button"
        onClick={() => setOpen((o) => !o)}
        className="flex items-center gap-1.5 h-9 px-2.5 rounded-lg border border-border bg-card hover:bg-muted text-sm font-medium whitespace-nowrap shrink-0 transition"
        aria-label="Switch language"
      >
        {locale === "km" ? <CambodiaFlag /> : <UkFlag />}
        <span className="khmer-safe">{locale === "km" ? "ខ្មែរ" : "EN"}</span>
        <ChevronDown className="w-3.5 h-3.5 text-fg-muted" />
      </button>
      {open && (
        <div className="absolute right-0 mt-1.5 w-36 rounded-xl border border-border bg-card shadow-lg z-[130] py-1">
          <button
            type="button"
            onClick={() => { onChange("en"); setOpen(false); }}
            className={`w-full flex items-center gap-2 px-3 py-2 text-sm hover:bg-muted text-left ${locale === "en" ? "text-primary font-semibold bg-accent/50" : ""}`}
          >
            <UkFlag /> English
          </button>
          <button
            type="button"
            onClick={() => { onChange("km"); setOpen(false); }}
            className={`w-full flex items-center gap-2 px-3 py-2 text-sm hover:bg-muted text-left khmer-safe ${locale === "km" ? "text-primary font-semibold bg-accent/50" : ""}`}
          >
            <CambodiaFlag /> ភាសាខ្មែរ
          </button>
        </div>
      )}
    </div>
  );
}
