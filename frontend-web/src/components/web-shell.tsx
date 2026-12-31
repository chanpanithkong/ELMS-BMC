"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { GraduationCap, Flame, Moon, Sun, User, LogOut } from "lucide-react";
import { useEffect, useState } from "react";
import { useWebAuth } from "@/components/auth-provider";
import { LanguageSwitcher } from "@/components/language-switcher";

export function WebShell({ children }: { children: React.ReactNode }) {
  const { user, locale, setLocale, currency, toggleCurrency, t, logout } = useWebAuth();
  const pathname = usePathname();
  const [dark, setDark] = useState(false);

  useEffect(() => {
    setDark(document.documentElement.classList.contains("dark"));
  }, []);

  const toggleDark = () => {
    const next = !dark;
    setDark(next);
    document.documentElement.classList.toggle("dark", next);
    localStorage.setItem("elms_web_theme", next ? "dark" : "light");
  };

  const navLink = (href: string, label: string) => {
    const active = pathname === href || (href !== "/" && pathname.startsWith(href));
    return (
      <Link
        href={href}
        className={`px-3 py-1.5 rounded-lg text-sm font-medium whitespace-nowrap shrink-0 khmer-safe transition ${
          active ? "bg-accent text-primary" : "text-fg-muted hover:text-fg hover:bg-muted"
        }`}
      >
        {label}
      </Link>
    );
  };

  return (
    <div className="min-h-screen flex flex-col bg-bg text-fg">
      <header className="sticky top-0 z-40 border-b border-border bg-card/95 backdrop-blur">
        <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between gap-3">
          <div className="flex items-center gap-4 min-w-0">
            <Link href="/" className="flex items-center gap-2 font-bold text-base whitespace-nowrap shrink-0">
              <span className="h-9 w-9 rounded-xl bg-primary text-primary-fg flex items-center justify-center">
                <GraduationCap className="w-5 h-5" />
              </span>
              <span className="hidden sm:inline">ICT BMC Academy</span>
            </Link>
            <nav className="hidden md:flex items-center gap-1">
              {navLink("/", t("Catalog"))}
              {navLink("/my-learning", t("My Learning"))}
              {navLink("/verify", t("Verify Certificate"))}
            </nav>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            {user && user.streak_days > 0 && (
              <Link
                href="/my-learning"
                className="hidden sm:inline-flex items-center gap-1 h-9 px-2.5 rounded-lg bg-warning-soft text-warning text-xs font-semibold whitespace-nowrap shrink-0 tabular-nums"
              >
                <Flame className="w-3.5 h-3.5" /> {user.streak_days}d
              </Link>
            )}
            <button
              type="button"
              onClick={toggleCurrency}
              className="h-9 px-2.5 rounded-lg border border-border bg-card hover:bg-muted text-xs font-semibold whitespace-nowrap shrink-0 tabular-nums"
            >
              {currency === "USD" ? "$ USD" : "៛ KHR"}
            </button>
            <LanguageSwitcher locale={locale} onChange={setLocale} />
            <button
              type="button"
              onClick={toggleDark}
              className="h-9 w-9 rounded-lg border border-border bg-card hover:bg-muted flex items-center justify-center shrink-0"
              aria-label="Toggle theme"
            >
              {dark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
            </button>
            {user ? (
              <div className="flex items-center gap-1.5 shrink-0">
                <Link
                  href="/profile"
                  className="h-9 px-2.5 rounded-lg border border-border bg-card hover:bg-muted text-sm font-medium inline-flex items-center gap-1.5 whitespace-nowrap shrink-0"
                >
                  <User className="w-4 h-4 text-primary" />
                  <span className="hidden lg:inline max-w-[120px] truncate">{user.full_name}</span>
                </Link>
                <button
                  type="button"
                  onClick={logout}
                  className="h-9 w-9 rounded-lg border border-border bg-card hover:bg-danger-soft hover:text-danger flex items-center justify-center shrink-0"
                  aria-label="Sign out"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <Link
                href="/login"
                className="h-9 px-4 rounded-lg bg-primary text-primary-fg text-sm font-semibold inline-flex items-center whitespace-nowrap shrink-0 hover:opacity-90 transition khmer-safe"
              >
                {t("Sign In")}
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">{children}</main>

      <footer className="border-t border-border bg-card mt-12">
        <div className="max-w-7xl mx-auto px-4 py-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 text-sm text-fg-muted">
          <div>
            <div className="font-semibold text-fg">ICT BMC Digital Academy</div>
            <div className="khmer-safe">បណ្ឌិត្យសភាឌីជីថល ICT BMC · Kingdom of Cambodia</div>
          </div>
          <div className="flex flex-wrap gap-4">
            <Link href="/" className="hover:text-primary khmer-safe">{t("Catalog")}</Link>
            <Link href="/my-learning" className="hover:text-primary khmer-safe">{t("My Learning")}</Link>
            <Link href="/verify" className="hover:text-primary khmer-safe">{t("Verify Certificate")}</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
