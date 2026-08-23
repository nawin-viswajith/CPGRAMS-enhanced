import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/lib/auth-context";
import { LanguageProvider } from "@/lib/i18n";
import { TopNav } from "@/components/TopNav";
import { SessionExpiryBanner } from "@/components/SessionExpiryBanner";
import { ChatWidget } from "@/components/ChatWidget";

export const metadata: Metadata = {
  title: "GrievanceLens — Citizen Grievance Accountability Platform",
  description: "Tell us what went wrong. We'll show you who is responsible, by when, and proof it was fixed.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-slate-50 font-sans text-slate-900 antialiased">
        <LanguageProvider>
          <AuthProvider>
            <TopNav />
            <SessionExpiryBanner />
            <main id="main-content" tabIndex={-1} className="mx-auto max-w-6xl px-4 py-8 outline-none sm:px-6">
              {children}
            </main>
            <ChatWidget />
          </AuthProvider>
        </LanguageProvider>
      </body>
    </html>
  );
}
