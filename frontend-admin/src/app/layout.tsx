import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";
import { AppShell } from "@/components/app-shell";

export const metadata: Metadata = {
  title: "ICT BMC ELMS — Admin & Instructor Console",
  description: "Course Builder, Quiz Editor, Bakong KHQR Orders, Certificates, Reports, and RBAC.",
};

const prePaintScript = `
(function(){
  try {
    var t = localStorage.getItem('elms_admin_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
    var f = localStorage.getItem('elms_admin_font_size') || 'md';
    document.documentElement.setAttribute('data-font-size', f);
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+Khmer:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
        <script dangerouslySetInnerHTML={{ __html: prePaintScript }} />
      </head>
      <body>
        <AuthProvider>
          <AppShell>{children}</AppShell>
        </AuthProvider>
      </body>
    </html>
  );
}
