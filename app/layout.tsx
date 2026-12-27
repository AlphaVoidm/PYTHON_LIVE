import type { Metadata } from "next";
import type { ReactNode } from "react";
import "@fontsource/silkscreen/400.css";
import "@fontsource/silkscreen/700.css";
import "@fontsource/space-grotesk/500.css";
import "@fontsource/space-grotesk/700.css";
import "@fontsource/atkinson-hyperlegible/400.css";
import "@fontsource/atkinson-hyperlegible/700.css";
import "@fontsource/jetbrains-mono/400.css";
import "@fontsource/jetbrains-mono/500.css";
import "@fontsource/jetbrains-mono/700.css";
import "./globals.css";
import Providers from "./providers";
import { BottomTabs, RailNav, TopBar } from "@/components/shell/AppShell";

export const metadata: Metadata = {
  title: "Python Live — a pixel workshop for Python",
  description:
    "Learn Python deeply: real code execution in your browser, visualisations of how Python actually works, and lessons built to teach — not just tell.",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-theme="night" data-motion="full" suppressHydrationWarning>
      <body>
        <Providers>
          <TopBar />
          <div className="mx-auto max-w-[1500px] flex items-stretch">
            <RailNav />
            <main className="flex-1 min-w-0 pb-20 md:pb-10">{children}</main>
          </div>
          <BottomTabs />
        </Providers>
      </body>
    </html>
  );
}
