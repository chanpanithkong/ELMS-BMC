"use client";
import kmDict from "./locales/km.json";

export type Locale = "en" | "km";

export const LOCALE_KEY = "elms_web_locale";

export function getLocale(): Locale {
  if (typeof window === "undefined") return "km";
  const m = document.cookie.match(/(?:^|;\s*)elms_locale=(en|km)/);
  if (m) return m[1] as Locale;
  const saved = localStorage.getItem(LOCALE_KEY);
  return saved === "en" ? "en" : "km";
}

export function setLocale(loc: Locale) {
  if (typeof window === "undefined") return;
  localStorage.setItem(LOCALE_KEY, loc);
  document.cookie = `elms_locale=${loc}; path=/; max-age=31536000`;
}

export function tr(key: string, locale?: Locale): string {
  const loc = locale || getLocale();
  if (loc === "en") return key;
  const dict = kmDict as Record<string, string>;
  return dict[key] || key;
}

export function bi(en: string | null | undefined, kh: string | null | undefined, locale: Locale): string {
  if (locale === "km") return (kh && kh.trim()) || en || "";
  return en || kh || "";
}
