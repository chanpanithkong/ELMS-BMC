"use client";
import kmDict from "./locales/km.json";

export type Locale = "en" | "km";
const LOCALE_KEY = "elms_admin_locale";

export function getLocale(): Locale {
  if (typeof window === "undefined") return "en";
  const m = document.cookie.match(/(?:^|;\s*)elms_admin_locale=(en|km)/);
  if (m) return m[1] as Locale;
  return localStorage.getItem(LOCALE_KEY) === "km" ? "km" : "en";
}

export function setLocale(l: Locale) {
  localStorage.setItem(LOCALE_KEY, l);
  document.cookie = `elms_admin_locale=${l}; path=/; max-age=31536000`;
}

export function tr(key: string, locale?: Locale): string {
  const loc = locale || getLocale();
  if (loc === "en") return key;
  return (kmDict as Record<string, string>)[key] || key;
}
