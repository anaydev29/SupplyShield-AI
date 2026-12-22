import { AppShell } from "@/components/AppShell";
import { DemoDataBadge } from "@/components/DemoDataBadge";
import { RiskScorePill } from "@/components/RiskScorePill";
import { SplitBuyerTable } from "@/components/SplitBuyerTable";
import { DEMO_BUYER_SPLIT, DEMO_ROUTES } from "@/lib/demo-data";

export default function RescuePlannerPage() {
  return (
    <AppShell>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-800 bg-[#111a2c] px-4 py-3">
        <div>
          <h1 className="text-base font-semibold text-white">
            Rescue Case #RC-209 · 1,000 kg Fresh Produce Redistribution
          </h1>
          <p className="text-xs text-slate-400">
            Order cancelled · Compare split-buyer allocations and alternative routes before approval
          </p>
        </div>
        <DemoDataBadge label="ILLUSTRATIVE MOCKUP · SYNTHETIC DATA" />
      </div>

      <div className="grid gap-4 lg:grid-cols-[1.35fr_1fr]">
        <SplitBuyerTable allocations={DEMO_BUYER_SPLIT} targetKg={1000} />

        <div className="flex flex-col gap-3 rounded-xl border border-slate-800 bg-[#111a2c] p-4">
          <div>
            <h2 className="text-sm font-semibold text-white">Route Comparison</h2>
            <p className="text-[11px] text-slate-400">
              Powered by self-hosted OSRM or deterministic offline fallback
            </p>
          </div>
          {DEMO_ROUTES.map((route) => (
            <div
              key={route.routeId}
              className={`rounded-lg border p-3.5 ${
                route.recommended
                  ? "border-emerald-500/60 bg-emerald-500/10"
                  : "border-slate-800 bg-[#0d1626]"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold text-white">{route.label}</span>
                {route.recommended ? (
                  <span className="rounded bg-emerald-500/20 px-1.5 py-0.5 text-[10px] font-semibold text-emerald-300">
                    Fastest
                  </span>
                ) : null}
              </div>
              <div className="mt-3 grid grid-cols-3 gap-2 text-[11px]">
                <div>
                  <span className="block text-slate-400">Distance</span>
                  <span className="font-semibold text-slate-100">{route.distanceKm} km</span>
                </div>
                <div>
                  <span className="block text-slate-400">ETA</span>
                  <span className="font-semibold text-slate-100">{route.estimatedMinutes} min</span>
                </div>
                <div>
                  <span className="block text-slate-400">Est. Fuel</span>
                  <span className="font-semibold text-slate-100">
                    ₹{route.estimatedFuelCostInr.toLocaleString("en-IN")}
                  </span>
                </div>
              </div>
              <div className="mt-3 flex items-center justify-between text-[11px]">
                <span className="text-emerald-300">
                  {route.timeSavedMinutes > 0
                    ? `Saves ~${route.timeSavedMinutes} min vs delayed route`
                    : "Baseline congested corridor"}
                </span>
                <RiskScorePill level={route.relativeRisk} />
              </div>
            </div>
          ))}
        </div>
      </div>
    </AppShell>
  );
}
