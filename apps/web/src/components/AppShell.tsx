"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Activity, Bot, FileCheck2, MapPin, Shield, Warehouse } from "lucide-react";
import { DemoDataBadge } from "./DemoDataBadge";

const NAV_ITEMS = [
  { href: "/", label: "Command Center", icon: Activity },
  { href: "/rescue-planner", label: "Rescue Planner", icon: MapPin },
  { href: "/warehouses", label: "Warehouses", icon: Warehouse },
  { href: "/agents", label: "Agents", icon: Bot },
  { href: "/audit", label: "Audit Logs", icon: FileCheck2 },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="flex min-h-screen flex-col bg-[#0b1220] text-slate-100">
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#0b1220]/95 backdrop-blur">
        <div className="mx-auto flex max-w-[1440px] flex-wrap items-center justify-between gap-3 px-4 py-3 sm:px-6">
          <Link href="/" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-500/15 text-emerald-400 ring-1 ring-emerald-500/30">
              <Shield className="h-5 w-5" />
            </div>
            <div>
              <div className="text-sm font-semibold leading-tight text-white">SupplyShield AI</div>
              <div className="text-[11px] text-slate-400">Rescue Command Center</div>
            </div>
          </Link>

          <nav className="flex flex-wrap items-center gap-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium transition ${
                    active
                      ? "bg-emerald-500/15 text-emerald-300 ring-1 ring-emerald-500/30"
                      : "text-slate-400 hover:bg-slate-800/60 hover:text-slate-200"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-2.5">
            <DemoDataBadge />
            <Link
              href="/login"
              className="rounded-lg border border-slate-700 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-emerald-500/50 hover:text-emerald-300"
            >
              Sign In
            </Link>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-[1440px] flex-1 px-4 py-5 sm:px-6">{children}</main>

      <footer className="border-t border-slate-800/80 px-6 py-3 text-center text-[11px] text-slate-500">
        Open-source Apache-2.0 · Relative spoilage-risk estimates do NOT establish microbiological
        food safety. All demo capacities, prices, and commitments are synthetic placeholders.
      </footer>
    </div>
  );
}
