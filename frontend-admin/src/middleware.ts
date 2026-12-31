import { NextRequest, NextResponse } from "next/server";

const LOCALES = ["en", "km"];

export function middleware(req: NextRequest) {
  const { pathname } = req.nextUrl;
  if (
    pathname.startsWith("/_next") ||
    pathname.startsWith("/api/") ||
    pathname.startsWith("/health/") ||
    pathname.includes(".")
  ) {
    return NextResponse.next();
  }
  const seg = pathname.split("/")[1];
  if (LOCALES.includes(seg)) {
    const rest = pathname.slice(seg.length + 1) || "/";
    const url = req.nextUrl.clone();
    url.pathname = rest;
    const res = NextResponse.rewrite(url);
    res.headers.set("x-elms-locale", seg);
    res.cookies.set("elms_admin_locale", seg, { path: "/", maxAge: 31536000 });
    return res;
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!_next/static|_next/image|favicon.ico).*)"],
};
