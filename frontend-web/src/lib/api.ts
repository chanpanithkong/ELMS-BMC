export const TOKEN_KEY = "elms_web_access_token";
export const REFRESH_KEY = "elms_web_refresh_token";
export const USER_KEY = "elms_web_user";
export const CURRENCY_KEY = "elms_web_currency";

export interface WebUser {
  id: string;
  full_name: string;
  email: string;
  phone?: string | null;
  role: string;
  preferred_locale: "en" | "km";
  streak_days: number;
  telegram_linked?: boolean;
  reminders_opt_in?: boolean;
}

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(TOKEN_KEY);
}

export function setAuth(token: string, refreshToken: string | null, user: WebUser) {
  if (typeof window === "undefined") return;
  localStorage.setItem(TOKEN_KEY, token);
  if (refreshToken) localStorage.setItem(REFRESH_KEY, refreshToken);
  localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function clearAuth() {
  if (typeof window === "undefined") return;
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_KEY);
  localStorage.removeItem(USER_KEY);
}

export function getStoredUser(): WebUser | null {
  if (typeof window === "undefined") return null;
  try {
    const raw = localStorage.getItem(USER_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export async function apiFetch<T = any>(path: string, opts: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(opts.body instanceof FormData ? {} : { "Content-Type": "application/json" }),
    ...(opts.headers as Record<string, string> | undefined),
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(path.startsWith("/") ? path : `/api/v1/${path}`, {
    ...opts,
    headers,
    credentials: "include",
  });

  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    let code = "ERROR";
    try {
      const err = await res.json();
      msg = err.message || err.detail?.message || err.detail || msg;
      code = err.code || err.detail?.code || code;
    } catch {
      /* ignore */
    }
    const e: any = new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
    e.code = code;
    e.status = res.status;
    throw e;
  }

  if (res.status === 204) return undefined as T;
  return res.json();
}

export async function downloadFile(path: string, filename: string) {
  const token = getToken();
  const res = await fetch(path.startsWith("/") ? path : `/api/v1/${path}`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
    credentials: "include",
  });
  if (!res.ok) {
    throw new Error(`Download failed (${res.status})`);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export function formatUsd(val: string | number): string {
  const num = Number(val || 0);
  return `$${num.toFixed(2)}`;
}

export function formatKhr(val: string | number): string {
  const num = Math.round(Number(val || 0));
  return `៛${num.toLocaleString("en-US")}`;
}

export function formatDuration(secs: number): string {
  if (!secs || secs <= 0) return "0m";
  const m = Math.round(secs / 60);
  if (m < 60) return `${m}m`;
  const h = Math.floor(m / 60);
  const rem = m % 60;
  return rem ? `${h}h ${rem}m` : `${h}h`;
}
