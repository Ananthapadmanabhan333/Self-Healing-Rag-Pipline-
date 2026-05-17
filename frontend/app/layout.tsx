import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Self-Healing RAG Pipeline Control Center",
  description: "Enterprise Autonomous Retrieval Intelligence Operating System. Autonomously retrieves, critiques, validates, and heals model generations.",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700&family=Fira+Code:wght@400;500&display=swap" rel="stylesheet" />
      </head>
      <body className="antialiased bg-gradient-premium min-h-screen text-slate-100 selection:bg-[#00f2fe]/30 selection:text-white">
        {children}
      </body>
    </html>
  );
}
