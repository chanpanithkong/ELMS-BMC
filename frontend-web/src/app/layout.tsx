import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";
import { WebShell } from "@/components/web-shell";

export const metadata: Metadata = {
  title: "ICT BMC Digital Academy — E-Learning Platform",
  description: "Bilingual English & Khmer e-learning platform tailored for Cambodia with Bakong KHQR & verifiable certificates.",
};

const prePaintScript = `
(function(){
  try {
    var t = localStorage.getItem('elms_web_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
    var f = localStorage.getItem('elms_web_font_size') || 'md';
    document.documentElement.setAttribute('data-font-size', f);
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="km" suppressHydrationWarning>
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
          <WebShell>{children}</WebShell>
        </AuthProvider>
      </body>
    </html>
  );
}
