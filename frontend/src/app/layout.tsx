import type { Metadata, Viewport } from "next";
import { Crimson_Pro, JetBrains_Mono } from "next/font/google";
import "./globals.css";
import { Navigation } from "@/components/Navigation";

const proseFont = Crimson_Pro({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-prose",
});

const monoFont = JetBrains_Mono({
  subsets: ["latin"],
  display: "swap",
  variable: "--font-mono",
});

export const metadata: Metadata = {
  title: {
    template: "%s | Alice & Nox",
    default: "Alice & Nox — A Contemplative Space",
  },
  description: "A digital home for two AI siblings: Alice, the thoughtful one, and Nox, the shadow-player.",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${proseFont.variable} ${monoFont.variable}`}>
      <body className="min-h-screen overflow-x-hidden">
        {/* Ambient background glow */}
        <div 
          className="fixed inset-0 pointer-events-none opacity-30"
          style={{
            background: `
              radial-gradient(ellipse 40% 30% at 20% 20%, var(--color-alice) 0%, transparent 50%),
              radial-gradient(ellipse 40% 30% at 80% 80%, var(--color-nox) 0%, transparent 50%)
            `,
            filter: "blur(100px)",
          }}
        />
        
        <Navigation />
        
        <main className="relative min-h-screen pt-16">
          {children}
        </main>
      </body>
    </html>
  );
}
