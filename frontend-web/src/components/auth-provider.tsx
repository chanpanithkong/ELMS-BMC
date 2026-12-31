"use client";
import React, { createContext, useContext, useEffect, useState } from "react";
import { apiFetch, clearAuth, CURRENCY_KEY, getStoredUser, getToken, setAuth, WebUser } from "@/lib/api";
import { getLocale, Locale, setLocale as persistLocale, tr } from "@/lib/i18n";

interface WebCtx {
  user: WebUser | null;
  loading: boolean;
  locale: Locale;
  currency: "USD" | "KHR";
  setLocale: (l: Locale) => void;
  toggleCurrency: () => void;
  t: (k: string) => string;
  loginWithToken: (token: string, refresh: string | null, u: WebUser) => void;
  logout: () => Promise<void>;
  refreshMe: () => Promise<void>;
}

const Ctx = createContext<WebCtx | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<WebUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [locale, setLoc] = useState<Locale>("km");
  const [currency, setCurrency] = useState<"USD" | "KHR">("USD");

  useEffect(() => {
    setLoc(getLocale());
    const savedCur = localStorage.getItem(CURRENCY_KEY);
    if (savedCur === "KHR") setCurrency("KHR");
    const cached = getStoredUser();
    if (cached) setUser(cached);

    const tok = getToken();
    if (!tok) {
      const tg = typeof window !== "undefined" ? (window as any).Telegram?.WebApp : null;
      if (tg?.initData) {
        tg.ready?.();
        tg.expand?.();
        apiFetch<{ access_token: string; refresh_token?: string; user: WebUser }>("/api/v1/auth/telegram-login", {
          method: "POST",
          body: JSON.stringify({ init_data: tg.initData }),
        })
          .then((res) => {
            setAuth(res.access_token, res.refresh_token || null, res.user);
            setUser(res.user);
          })
          .catch(() => {
            /* fallback to guest */
          })
          .finally(() => setLoading(false));
        return;
      }
      setLoading(false);
      return;
    }
    apiFetch<WebUser>("/api/v1/auth/me")
      .then((u) => {
        setUser(u);
        localStorage.setItem("elms_web_user", JSON.stringify(u));
      })
      .catch(() => {
        clearAuth();
        setUser(null);
      })
      .finally(() => setLoading(false));
  }, []);

  const changeLocale = (l: Locale) => {
    setLoc(l);
    persistLocale(l);
  };

  const toggleCurrency = () => {
    setCurrency((prev) => {
      const next = prev === "USD" ? "KHR" : "USD";
      localStorage.setItem(CURRENCY_KEY, next);
      return next;
    });
  };

  const loginWithToken = (token: string, refresh: string | null, u: WebUser) => {
    setAuth(token, refresh, u);
    setUser(u);
  };

  const logout = async () => {
    try {
      await apiFetch("/api/v1/auth/logout", { method: "POST" });
    } catch {
      /* ignore */
    }
    clearAuth();
    setUser(null);
  };

  const refreshMe = async () => {
    const u = await apiFetch<WebUser>("/api/v1/auth/me");
    setUser(u);
    localStorage.setItem("elms_web_user", JSON.stringify(u));
  };

  return (
    <Ctx.Provider
      value={{
        user,
        loading,
        locale,
        currency,
        setLocale: changeLocale,
        toggleCurrency,
        t: (k: string) => tr(k, locale),
        loginWithToken,
        logout,
        refreshMe,
      }}
    >
      {children}
    </Ctx.Provider>
  );
}

export function useWebAuth() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useWebAuth must be inside AuthProvider");
  return ctx;
}
