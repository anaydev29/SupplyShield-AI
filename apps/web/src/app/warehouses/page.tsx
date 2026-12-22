"use client";

import { useState } from "react";
import { AppShell } from "@/components/AppShell";
import { DemoDataBadge } from "@/components/DemoDataBadge";
import { DEMO_WAREHOUSES } from "@/lib/demo-data";
import type { TempZone } from "@/lib/types";

const FILTERS: Array<TempZone | "all"> = ["all", "cool", "chilled", "frozen", "ambient"];

export default function WarehousesPage() {
  const [zone, setZone] = useState<TempZone | "all">("all");
  const filtered =
    zone === "all" ? DEMO_WAREHOUSES : DEMO_WAREHOUSES.filter((w) => w.tempZone === zone);

  return (
    <AppShell>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-lg font-semibold text-white">Cold-Storage Capacity Explorer</h1>
          <p className="text-xs text-slate-400">
            PostGIS radius & temperature-zone compatibility search (`GET /api/v1/warehouses/nearby`)
          </p>
        </div>
        <div className="flex flex-wrap gap-1.5">
          {FILTERS.map((item) => (
            <button
              key={item}
              type="button"
              onClick={() => setZone(item)}
              className={`rounded-lg border px-2.5 py-1 text-xs capitalize transition ${
                zone === item
                  ? "border-emerald-500/60 bg-emerald-500/15 text-emerald-300"
                  : "border-slate-700 text-slate-400 hover:text-slate-200"
              }`}
            >
              {item}
            </button>
          ))}
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {filtered.map((wh) => {
          const pctFree = Math.round((wh.availableCapacityKg / wh.totalCapacityKg) * 100);
          return (
            <div
              key={wh.id}
              className="rounded-xl border border-slate-800 bg-[#111a2c] p-4"
            >
              <div className="flex items-start justify-between gap-2">
                <div>
                  <h2 className="text-sm font-semibold text-white">{wh.name}</h2>
                  <p className="text-xs text-slate-400">
                    {wh.city} · {wh.distanceKm} km away
                  </p>
                </div>
                <span className="rounded-md bg-slate-800 px-2 py-0.5 text-[10px] font-semibold uppercase text-emerald-300">
                  {wh.tempZone}
                </span>
              </div>

              <div className="mt-4">
                <div className="mb-1 flex justify-between text-xs">
                  <span className="text-slate-400">Available Capacity</span>
                  <span className="font-semibold text-white">
                    {wh.availableCapacityKg.toLocaleString("en-IN")} /{" "}
                    {wh.totalCapacityKg.toLocaleString("en-IN")} kg
                  </span>
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
                  <div className="h-full bg-emerald-500" style={{ width: `${pctFree}%` }} />
                </div>
              </div>

              <div className="mt-4 flex items-center justify-between text-[11px] text-slate-400">
                <span>₹{wh.costPerKgDayInr.toFixed(2)} / kg / day</span>
                <DemoDataBadge label={wh.dataSource.toUpperCase()} />
              </div>
              <p className="mt-2 text-[10px] text-slate-500">Verified at: {wh.verifiedAt}</p>
            </div>
          );
        })}
      </div>

      {filtered.length === 0 ? (
        <div className="rounded-xl border border-slate-800 bg-[#111a2c] p-8 text-center text-xs text-slate-400">
          No demo warehouses registered for temperature zone &ldquo;{zone}&rdquo;.
        </div>
      ) : null}
    </AppShell>
  );
}
