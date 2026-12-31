"use client";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import React, { useEffect, useRef, useState } from "react";
import {
  LayoutDashboard, BookOpen, HelpCircle, CreditCard, Users, Award, Send,
  BarChart3, Settings, PanelLeft, Search, Moon, Sun, LogOut, User,
  GraduationCap, Maximize2, Film, Briefcase, MessageSquare, Plus, Bell, X, CheckCheck,
} from "lucide-react";
import { apiFetch } from "@/lib/api";
import { useAdminAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";
import { Tooltip } from "@/components/ui";
import { DashboardSkeleton } from "@/components/skeletons";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", mod: "DSH", icon: LayoutDashboard },
  { href: "/courses", label: "Courses", mod: "CUR", icon: BookOpen },
  { href: "/media", label: "Media Library", mod: "VID", icon: Film },
  { href: "/quizzes", label: "Quizzes", mod: "QIZ", icon: HelpCircle },
  { href: "/orders", label: "Orders & Payments", mod: "ORD", icon: CreditCard },
  { href: "/students", label: "Students & Enrollments", mod: "ENR", icon: Users },
  { href: "/instructors", label: "Instructors & Payouts", mod: "INS", icon: Briefcase },
  { href: "/certificates", label: "Certificates", mod: "CRT", icon: Award },
  { href: "/engagement", label: "Engagement & Support", mod: "ENG", icon: MessageSquare },
  { href: "/telegram", label: "Telegram Bot", mod: "TGB", icon: Send },
  { href: "/reports", label: "Reports & Journal", mod: "RPT", icon: BarChart3 },
  { href: "/settings", label: "Settings & RBAC", mod: "ADM", icon: Settings },
];

const ACCENTS = [
  { id: "sky", label: "Sky", swatch: "#0284c7", soft: "rgba(2,132,199,0.12)" },
  { id: "indigo", label: "Indigo", swatch: "#4f46e5", soft: "rgba(79,70,229,0.12)" },
  { id: "emerald", label: "Emerald", swatch: "#059669", soft: "rgba(5,150,105,0.12)" },
  { id: "amber", label: "Amber", swatch: "#d97706", soft: "rgba(217,119,6,0.12)" },
  { id: "rose", label: "Rose", swatch: "#e11d48", soft: "rgba(225,29,72,0.12)" },
];

function applyAccent(id: string) {
  const found = ACCENTS.find((a) => a.id === id) || ACCENTS[0];
  document.documentElement.style.setProperty("--primary", found.swatch);
  document.documentElement.style.setProperty("--accent", found.soft);
  localStorage.setItem("elms_admin_accent", found.id);
}

export function AppShell({ children }: { children: React.ReactNode }) {
  const { user, loading, locale, setLocale, t, can, logout } = useAdminAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [collapsed, setCollapsed] = useState(false);
  const [dark, setDark] = useState(false);
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const [quickOpen, setQuickOpen] = useState(false);
  const [notifOpen, setNotifOpen] = useState(false);
  const [notifs, setNotifs] = useState<any[]>([]);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchRes, setSearchRes] = useState<{ courses: any[]; users: any[]; orders: any[] }>({ courses: [], users: [], orders: [] });
  const sidebarRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
    const savedAccent = localStorage.getItem("elms_admin_accent");
    if (savedAccent) applyAccent(savedAccent);
    const savedScroll = sessionStorage.getItem("elms_admin_sidebar_scroll");
    if (sidebarRef.current && savedScroll) sidebarRef.current.scrollTop = Number(savedScroll);
  }, [pathname]);

  useEffect(() => {
    if (!loading && !user && pathname !== "/login") {
      router.replace("/login");
    }
  }, [loading, user, pathname, router]);

  useEffect(() => {
    if (!user) return;
    apiFetch("/api/v1/notifications").then((rows) => setNotifs(rows || [])).catch(() => {});
  }, [user, pathname]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((o) => !o);
      } else if (e.key === "Escape") {
        setSearchOpen(false);
        setQuickOpen(false);
        setNotifOpen(false);
        setUserMenuOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    if (!searchOpen) return;
    const id = setTimeout(() => {
      if (!searchQuery.trim()) {
        setSearchRes({ courses: [], users: [], orders: [] });
        return;
      }
      apiFetch(`/api/v1/search?q=${encodeURIComponent(searchQuery.trim())}`)
        .then(setSearchRes)
        .catch(() => {});
    }, 200);
    return () => clearTimeout(id);
  }, [searchQuery, searchOpen]);

  if (pathname === "/login") return <>{children}</>;
  if (loading || !user) return <div className="p-8"><DashboardSkeleton /></div>;

  const toggleDark = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("elms_admin_theme", next ? "dark" : "light");
  };

  const setFontSize = (sz: string) => {
    document.documentElement.setAttribute("data-font-size", sz);
    localStorage.setItem("elms_admin_font_size", sz);
  };

  const markAllRead = async () => {
    await apiFetch("/api/v1/notifications/read-all", { method: "POST" });
    setNotifs((prev) => prev.map((n) => ({ ...n, read_at: n.read_at || new Date().toISOString() })));
  };

  const unreadCount = notifs.filter((n) => !n.read_at).length;
  const visibleNav = NAV_ITEMS.filter((it) => can(it.mod, "V") || it.mod === "DSH");

  return (
    <div className="min-h-screen flex bg-bg text-fg">
      {/* Sticky 100vh Collapsible Sidebar */}
      <aside
        className={`sticky top-0 h-screen flex flex-col bg-sidebar text-slate-200 border-r border-slate-800 transition-all shrink-0 ${
          collapsed ? "w-[72px]" : "w-64"
        }`}
      >
        <div className="h-16 px-4 flex items-center gap-2.5 border-b border-slate-800">
          <span className="h-9 w-9 rounded-xl bg-sky-500 text-slate-950 flex items-center justify-center shrink-0">
            <GraduationCap className="w-5 h-5" />
          </span>
          {!collapsed && (
            <div className="min-w-0">
              <div className="font-bold text-sm text-white truncate">ICT BMC ELMS</div>
              <div className="text-[11px] text-slate-400 truncate">Admin Console</div>
            </div>
          )}
        </div>

        <div
          ref={sidebarRef}
          onScroll={(e) => sessionStorage.setItem("elms_admin_sidebar_scroll", String(e.currentTarget.scrollTop))}
          className="flex-1 overflow-y-auto py-3 px-2.5 space-y-1"
        >
          {visibleNav.map((item) => {
            const Icon = item.icon;
            const active = pathname === item.href || pathname.startsWith(`${item.href}/`);
            const linkEl = (
              <Link
                key={item.href}
                href={item.href}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition whitespace-nowrap ${
                  active ? "bg-sky-500/20 text-sky-300 border border-sky-400/20" : "text-slate-300 hover:bg-slate-800 hover:text-white"
                } ${collapsed ? "justify-center px-0" : ""}`}
              >
                <Icon className="w-4 h-4 shrink-0" />
                {!collapsed && <span className="truncate khmer-safe">{t(item.label)}</span>}
              </Link>
            );
            return collapsed ? <Tooltip key={item.href} text={t(item.label)}>{linkEl}</Tooltip> : linkEl;
          })}
        </div>

        <div className="p-3 border-t border-slate-800">
          <Link
            href="/account"
            className={`flex items-center gap-2.5 p-2 rounded-xl bg-slate-800/70 hover:bg-slate-800 transition ${collapsed ? "justify-center" : ""}`}
          >
            <div className="h-8 w-8 rounded-full bg-sky-500 text-slate-950 font-bold text-xs flex items-center justify-center shrink-0">
              {user.full_name.slice(0, 2).toUpperCase()}
            </div>
            {!collapsed && (
              <div className="min-w-0 flex-1">
                <div className="text-xs font-semibold text-white truncate">{user.full_name}</div>
                <div className="text-[10px] text-sky-300 truncate">{user.rbac_roles?.join(", ") || user.role}</div>
              </div>
            )}
          </Link>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 h-16 border-b border-border bg-card/95 backdrop-blur px-4 md:px-6 flex items-center justify-between gap-3">
          <div className="flex items-center gap-2 min-w-0">
            <button
              type="button"
              onClick={() => setCollapsed((c) => !c)}
              className="h-9 w-9 rounded-lg border border-border bg-card hover:bg-muted flex items-center justify-center shrink-0"
              aria-label="Toggle sidebar"
            >
              <PanelLeft className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="hidden sm:flex items-center gap-2 h-9 px-3 rounded-lg border border-border bg-bg hover:bg-muted text-fg-muted text-xs w-64 text-left"
            >
              <Search className="w-3.5 h-3.5 shrink-0" />
              <span className="truncate flex-1">{t("Search")}…</span>
              <kbd className="px-1.5 py-0.5 text-[10px] rounded bg-muted border border-border font-mono">Ctrl+K</kbd>
            </button>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <span className="hidden md:inline-flex h-9 px-3 rounded-lg border border-border bg-muted text-xs font-semibold items-center tabular-nums whitespace-nowrap">
              $1 = ៛4,100
            </span>

            {/* Quick Create Popover */}
            <div className="relative">
              <button
                type="button"
                onClick={() => { setQuickOpen((o) => !o); setNotifOpen(false); setUserMenuOpen(false); }}
                className="h-9 w-9 rounded-lg bg-primary text-primary-fg hover:opacity-90 flex items-center justify-center shrink-0"
                aria-label="Quick create"
              >
                <Plus className="w-4 h-4" />
              </button>
              {quickOpen && (
                <div className="absolute right-0 mt-1.5 w-48 rounded-xl border border-border bg-card shadow-xl z-[130] p-1.5 space-y-0.5 text-sm">
                  <Link href="/courses" onClick={() => setQuickOpen(false)} className="block px-3 py-2 rounded-lg hover:bg-muted khmer-safe">{t("New Course")}</Link>
                  <Link href="/students" onClick={() => setQuickOpen(false)} className="block px-3 py-2 rounded-lg hover:bg-muted khmer-safe">{t("Manual Enroll")}</Link>
                  <Link href="/orders" onClick={() => setQuickOpen(false)} className="block px-3 py-2 rounded-lg hover:bg-muted khmer-safe">{t("New Coupon")}</Link>
                  <Link href="/engagement" onClick={() => setQuickOpen(false)} className="block px-3 py-2 rounded-lg hover:bg-muted khmer-safe">{t("New Announcement")}</Link>
                </div>
              )}
            </div>

            {/* Notifications Dropdown */}
            <div className="relative">
              <button
                type="button"
                onClick={() => { setNotifOpen((o) => !o); setQuickOpen(false); setUserMenuOpen(false); }}
                className="relative h-9 w-9 rounded-lg border border-border bg-card hover:bg-muted flex items-center justify-center shrink-0"
                aria-label="Notifications"
              >
                <Bell className="w-4 h-4" />
                {unreadCount > 0 && (
                  <span className="absolute -top-1 -right-1 h-4 min-w-[16px] px-1 rounded-full bg-danger text-white text-[10px] font-bold flex items-center justify-center tabular-nums">
                    {unreadCount}
                  </span>
                )}
              </button>
              {notifOpen && (
                <div className="absolute right-0 mt-1.5 w-80 rounded-xl border border-border bg-card shadow-xl z-[130] overflow-hidden">
                  <div className="px-3 py-2 border-b border-border flex items-center justify-between">
                    <span className="text-xs font-bold khmer-safe">{t("Notifications")}</span>
                    {unreadCount > 0 && (
                      <button type="button" onClick={markAllRead} className="text-[11px] text-primary font-semibold inline-flex items-center gap-1 hover:underline khmer-safe">
                        <CheckCheck className="w-3 h-3" /> {t("Mark all read")}
                      </button>
                    )}
                  </div>
                  <div className="max-h-72 overflow-y-auto divide-y divide-border">
                    {notifs.length === 0 ? (
                      <div className="p-4 text-xs text-fg-muted text-center">No notifications yet.</div>
                    ) : (
                      notifs.slice(0, 10).map((n) => (
                        <div key={n.id} className={`p-3 text-xs space-y-0.5 ${n.read_at ? "opacity-65" : "bg-accent/25"}`}>
                          <div className="font-semibold">{n.title_en}</div>
                          <div className="text-fg-muted">{n.body_en}</div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              )}
            </div>

            <LanguageSwitcher locale={locale} onChange={setLocale} />
            <button type="button" onClick={toggleDark} className="h-9 w-9 rounded-lg border border-border bg-card hover:bg-muted flex items-center justify-center shrink-0" aria-label="Theme">
              {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            <button
              type="button"
              onClick={() => document.documentElement.requestFullscreen?.()}
              className="hidden lg:flex h-9 w-9 rounded-lg border border-border bg-card hover:bg-muted items-center justify-center shrink-0"
              aria-label="Fullscreen"
            >
              <Maximize2 className="w-4 h-4" />
            </button>
            <div className="relative">
              <button
                type="button"
                onClick={() => { setUserMenuOpen((o) => !o); setQuickOpen(false); setNotifOpen(false); }}
                className="h-9 px-2.5 rounded-lg border border-border bg-card hover:bg-muted inline-flex items-center gap-1.5 text-sm font-medium whitespace-nowrap shrink-0"
              >
                <User className="w-4 h-4 text-primary" />
                <span className="hidden sm:inline max-w-[110px] truncate">{user.full_name}</span>
              </button>
              {userMenuOpen && (
                <div className="absolute right-0 mt-1.5 w-52 rounded-xl border border-border bg-card shadow-xl z-[130] p-2 space-y-1">
                  <div className="px-2 py-1 text-[11px] font-semibold text-fg-muted">Font Size</div>
                  <div className="flex gap-1 px-2 pb-1">
                    {["sm", "md", "lg", "xl"].map((s) => (
                      <button key={s} type="button" onClick={() => setFontSize(s)} className="flex-1 py-1 text-xs rounded border border-border hover:bg-muted uppercase">{s}</button>
                    ))}
                  </div>
                  <div className="px-2 py-1 text-[11px] font-semibold text-fg-muted">Accent Color</div>
                  <div className="flex items-center gap-2 px-2 pb-1">
                    {ACCENTS.map((a) => (
                      <button
                        key={a.id}
                        type="button"
                        title={a.label}
                        onClick={() => applyAccent(a.id)}
                        className="w-5 h-5 rounded-full border border-white/40 shadow hover:scale-110 transition"
                        style={{ backgroundColor: a.swatch }}
                      />
                    ))}
                  </div>
                  <div className="border-t border-border my-1" />
                  <Link href="/account" onClick={() => setUserMenuOpen(false)} className="block px-2.5 py-1.5 rounded-lg text-sm hover:bg-muted khmer-safe">{t("My Account")}</Link>
                  <button
                    type="button"
                    onClick={async () => { setUserMenuOpen(false); await logout(); router.push("/login"); }}
                    className="w-full text-left px-2.5 py-1.5 rounded-lg text-sm text-danger hover:bg-danger-soft inline-flex items-center gap-1.5 khmer-safe"
                  >
                    <LogOut className="w-3.5 h-3.5" /> {t("Sign Out")}
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 md:p-6 max-w-[1600px] w-full mx-auto">{children}</main>
      </div>

      {/* Ctrl+K Global Command Palette */}
      {searchOpen && (
        <div className="fixed inset-0 z-[150] bg-slate-950/60 backdrop-blur-sm flex items-start justify-center pt-24 px-4" onClick={() => setSearchOpen(false)}>
          <div className="w-full max-w-xl rounded-2xl border border-border bg-card shadow-2xl overflow-hidden" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center gap-2 px-4 py-3 border-b border-border">
              <Search className="w-4 h-4 text-fg-muted" />
              <input
                autoFocus
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t("Search courses, users, orders...")}
                className="flex-1 bg-transparent text-sm outline-none"
              />
              <button type="button" onClick={() => setSearchOpen(false)} className="p-1 rounded hover:bg-muted">
                <X className="w-4 h-4" />
              </button>
            </div>
            <div className="max-h-96 overflow-y-auto p-2 space-y-3 text-sm">
              {!searchQuery.trim() ? (
                <div className="space-y-1">
                  <div className="px-2 py-1 text-[11px] font-semibold uppercase text-fg-muted">Quick Navigation</div>
                  {visibleNav.slice(0, 8).map((n) => (
                    <Link
                      key={n.href}
                      href={n.href}
                      onClick={() => setSearchOpen(false)}
                      className="flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-muted"
                    >
                      <n.icon className="w-4 h-4 text-primary" /> {t(n.label)}
                    </Link>
                  ))}
                </div>
              ) : (
                <>
                  {searchRes.courses.length > 0 && (
                    <div>
                      <div className="px-2 py-1 text-[11px] font-semibold uppercase text-fg-muted">Courses</div>
                      {searchRes.courses.map((c) => (
                        <Link key={c.id} href={c.href} onClick={() => setSearchOpen(false)} className="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-muted">
                          <span className="truncate font-medium">{c.title}</span>
                          <span className="text-xs text-fg-muted">{c.status}</span>
                        </Link>
                      ))}
                    </div>
                  )}
                  {searchRes.users.length > 0 && (
                    <div>
                      <div className="px-2 py-1 text-[11px] font-semibold uppercase text-fg-muted">Users</div>
                      {searchRes.users.map((u) => (
                        <Link key={u.id} href={u.href} onClick={() => setSearchOpen(false)} className="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-muted">
                          <span className="truncate font-medium">{u.name}</span>
                          <span className="text-xs text-fg-muted">{u.email}</span>
                        </Link>
                      ))}
                    </div>
                  )}
                  {searchRes.orders.length > 0 && (
                    <div>
                      <div className="px-2 py-1 text-[11px] font-semibold uppercase text-fg-muted">Orders</div>
                      {searchRes.orders.map((o) => (
                        <Link key={o.id} href={o.href} onClick={() => setSearchOpen(false)} className="flex items-center justify-between px-3 py-2 rounded-lg hover:bg-muted">
                          <span className="font-mono text-xs">{o.doc_no}</span>
                          <span className="text-xs font-semibold">${o.amount_usd} · {o.status}</span>
                        </Link>
                      ))}
                    </div>
                  )}
                  {searchRes.courses.length === 0 && searchRes.users.length === 0 && searchRes.orders.length === 0 && (
                    <div className="p-4 text-center text-xs text-fg-muted">No matching results.</div>
                  )}
                </>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
