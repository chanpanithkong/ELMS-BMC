"use client";
import React, { createContext, useContext, useEffect, useState } from "react";
import { AdminUser, apiFetch, clearAuth, getStoredUser, getToken, setAuth } from "@/lib/api";
import { getLocale, Locale, setLocale as persistLocale, tr } from "@/lib/i18n";

interface AdminCtx {
  user: AdminUser | null;
  loading: boolean;
  locale: Locale;
  setLocale: (l: Locale) => void;
  t: (k: string) => string;
  can: (mod: string, act: string) => boolean;
  loginWithToken: (token: string, refresh: string | null, u: AdminUser) => void;
  logout: () => Promise<void>;
}

const Ctx = createContext<AdminCtx | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AdminUser | null>(null);
  const [loading, setLoading] = useState(true);
  const [locale, setLoc] = useState<Locale>("en");

  useEffect(() => {
    setLoc(getLocale());
    const cached = getStoredUser();
    if (cached) setUser(cached);
    const tok = getToken();
    if (!tok) {
      setLoading(false);
      return;
    }
    apiFetch<AdminUser>("/api/v1/auth/me")
      .then((u) => {
        if (u.role === "student" && !u.rbac_roles?.includes("SA")) {
          clearAuth();
          setUser(null);
        } else {
          setUser(u);
          localStorage.setItem("elms_admin_user", JSON.stringify(u));
        }
      })
      .catch(() => { clearAuth(); setUser(null); })
      .finally(() => setLoading(false));
  }, []);

  const can = (mod: string, act: string) => {
    if (!user) return false;
    if (user.rbac_roles?.includes("SA")) return true;
    return (user.permissions?.[mod] || "").includes(act);
  };

  const loginWithToken = (token: string, refresh: string | null, u: AdminUser) => {
    setAuth(token, refresh, u);
    setUser(u);
  };

  const logout = async () => {
    try { await apiFetch("/api/v1/auth/logout", { method: "POST" }); } catch { /* ignore */ }
    clearAuth();
    setUser(null);
  };

  return (
    <Ctx.Provider
      value={{
        user,
        loading,
        locale,
        setLocale: (l) => { setLoc(l); persistLocale(l); },
        t: (k) => tr(k, locale),
        can,
        loginWithToken,
        logout,
      }}
    >
      {children}
    </Ctx.Provider>
  );
}

export function useAdminAuth() {
  const ctx = useContext(Ctx);
  if (!ctx) throw new Error("useAdminAuth must be inside AuthProvider");
  return ctx;
}
