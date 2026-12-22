"use client";

import { ArrowRight, CheckCircle2, Sprout, ThermometerSnowflake, Truck, Users } from "lucide-react";

const STEPS = [
  {
    step: "1",
    title: "Farm Harvest",
    detail: "Fresh crates dispatched (e.g., 5,000 kg Bihar tomatoes)",
    image: "/images/stage-farm-harvest.jpg",
    icon: Sprout,
    accent: "text-emerald-700 dark:text-emerald-300",
  },
  {
    step: "2",
    title: "Transit & IoT",
    detail: "Live GPS + temp/humidity alerts detect cooling faults early",
    image: "/images/stage-truck-transit.jpg",
    icon: Truck,
    accent: "text-amber-700 dark:text-amber-300",
  },
  {
    step: "3",
    title: "Sort & Cold Storage",
    detail: "AI ranks nearby compatible storage & quality triage",
    image: "/images/stage-quality-sorting.jpg",
    icon: ThermometerSnowflake,
    accent: "text-teal-700 dark:text-teal-300",
  },
  {
    step: "4",
    title: "Approve & Rescue",
    detail: "Human-approved reroute or split-buyer redistribution",
    image: "/images/concept-overview.jpg",
    icon: Users,
    accent: "text-emerald-700 dark:text-emerald-300",
  },
];

export function SupplyChainStrip() {
  return (
    <section className="agri-card mb-5 overflow-hidden rounded-2xl p-4 shadow-sm">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-sm font-semibold agri-text-primary">
            How SupplyShield AI Protects Every Harvest
          </h2>
          <p className="text-xs agri-text-secondary">
            Simple 4-step agricultural rescue flow — from farm crate to verified delivery
          </p>
        </div>
        <span className="inline-flex items-center gap-1 rounded-full bg-emerald-600/15 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-800 dark:text-emerald-300">
          <CheckCircle2 className="h-3.5 w-3.5" />
          Human Approval Always Required
        </span>
      </div>

      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        {STEPS.map((item, idx) => {
          const Icon = item.icon;
          return (
            <div
              key={item.step}
              className="agri-card-muted group relative flex flex-col overflow-hidden rounded-xl transition hover:-translate-y-0.5 hover:shadow-md"
            >
              <div className="relative h-28 w-full overflow-hidden">
                <img
                  src={item.image}
                  alt={item.title}
                  className="h-full w-full object-cover transition duration-300 group-hover:scale-105"
                />
                <span className="absolute left-2 top-2 rounded-full bg-black/65 px-2 py-0.5 text-[10px] font-bold text-white backdrop-blur-sm">
                  Step {item.step}
                </span>
                {idx < STEPS.length - 1 ? (
                  <span className="absolute right-2 top-2 hidden h-6 w-6 items-center justify-center rounded-full bg-emerald-700/85 text-white lg:flex">
                    <ArrowRight className="h-3.5 w-3.5" />
                  </span>
                ) : null}
              </div>
              <div className="p-3">
                <div className="flex items-center gap-1.5">
                  <Icon className={`h-4 w-4 ${item.accent}`} />
                  <h3 className="text-xs font-semibold agri-text-primary">{item.title}</h3>
                </div>
                <p className="mt-1 text-[11px] leading-snug agri-text-secondary">{item.detail}</p>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
