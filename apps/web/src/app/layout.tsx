import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SupplyShield AI — Agricultural Food Rescue Network",
  description:
    "Open-source, local-first Agentic AI platform for perishable food supply-chain monitoring, cold-chain protection, and human-approved food rescue.",
};

// Apply saved theme before hydration to avoid light/dark flash.
const themeInitScript = `
(function() {
  try {
    var saved = localStorage.getItem('supplyshield_theme');
    if (saved === 'dark') {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  } catch (e) {}
})();
`;

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeInitScript }} />
      </head>
      <body className="min-h-screen antialiased">
        <div className="agri-backdrop" aria-hidden="true" />
        <div className="agri-scrim" aria-hidden="true" />
        {children}
      </body>
    </html>
  );
}
