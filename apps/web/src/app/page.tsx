"use client";

import { useState } from "react";
import { AlertCircle, Thermometer, Truck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { CorridorMap } from "@/components/CorridorMap";
import { RescueApprovalCard } from "@/components/RescueApprovalCard";
import { RiskScorePill } from "@/components/RiskScorePill";
import { TempSparkline } from "@/components/TempSparkline";
import { DEMO_RESCUE_OPTIONS, DEMO_SHIPMENTS } from "@/lib/demo-data";

export default function CommandCenterPage() {
  const [selectedId, setSelectedId] = useState(DEMO_SHIPMENTS[0].id);
  const selected = DEMO_SHIPMENTS.find((s) => s.id === selectedId) ?? DEMO_SHIPMENTS[0];
  const highRiskCount = DEMO_SHIPMENTS.filter(
    (s) => s.riskLevel === "high" || s.riskLevel === "critical"
  ).length;

  return (
    <AppShell>
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-lg font-semibold text-white">Active Perishable Operations</h1>
          <p className="text-xs text-slate-400">
            Select a shipment to inspect corridor routing, cold-chain history, and AI rescue plans
          </p>
        </div>
        <span className="inline-flex items-center gap-1.5 rounded-full border border-red-500/40 bg-red-500/15 px-3 py-1 text-xs font-semibold text-red-300">
          <AlertCircle className="h-3.5 w-3.5" />
          {highRiskCount} Active High-Risk Alert{highRiskCount === 1 ? "" : "s"}
        </span>
      </div>

      <div className="grid gap-4 lg:grid-cols-[310px_1fr_360px]">
        {/* Left: Active Shipments */}
        <section className="flex flex-col gap-2.5 rounded-xl border border-slate-800 bg-[#111a2c] p-3.5">
          <h2 className="px-1 text-xs font-semibold uppercase tracking-wide text-slate-400">
            Active Shipments ({DEMO_SHIPMENTS.length})
          </h2>
          {DEMO_SHIPMENTS.map((shp) => {
            const active = shp.id === selected.id;
            return (
              <button
                key={shp.id}
                type="button"
                onClick={() => setSelectedId(shp.id)}
                className={`rounded-lg border p-3 text-left transition ${
                  active
                    ? "border-orange-500/60 bg-orange-500/10"
                    : "border-slate-800 bg-[#0d1626] hover:border-slate-700"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold text-white">
                    <Truck className="h-3.5 w-3.5 text-emerald-400" />
                    {shp.shipmentCode}
                  </span>
                  <RiskScorePill level={shp.riskLevel} score={shp.riskScore} />
                </div>
                <p className="mt-1 text-xs text-slate-300">
                  {shp.productName} · {shp.quantityKg.toLocaleString("en-IN")} kg
                </p>
                <p className="text-[11px] text-slate-400">
                  {shp.originName} → {shp.destinationName}
                </p>
                <div className="mt-2 flex items-center justify-between text-[11px]">
                  <span className="inline-flex items-center gap-1 text-slate-200">
                    <Thermometer className="h-3 w-3 text-amber-400" />
                    {shp.currentTempC}°C ({shp.targetRangeC})
                  </span>
                  <span className="text-slate-400">{shp.etaDeltaLabel}</span>
                </div>
              </button>
            );
          })}
        </section>

        {/* Center: Live Map & Sparkline */}
        <section className="flex flex-col gap-3">
          <CorridorMap shipment={selected} />
          <TempSparkline
            values={selected.tempHistoryC}
            thresholdC={selected.productName === "Leafy Greens" ? 4.0 : selected.productName === "Potatoes" ? 10.0 : 13.0}
            label={`${selected.shipmentCode} · Cargo Temperature History`}
          />
          <div className="rounded-xl border border-slate-800 bg-[#111a2c] p-3.5 text-[11px] text-slate-400">
            <strong className="text-slate-200">Safety & Data Notice:</strong> ML risk scores
            reflect relative quality-degradation risk only and do NOT establish microbiological food
            safety. Live API mode activates automatically after signing in with a backend JWT.
          </div>
        </section>

        {/* Right: AI Rescue Recommendation + HITL Gate */}
        <section>
          <RescueApprovalCard options={DEMO_RESCUE_OPTIONS} caseCode="RC-1042" />
        </section>
      </div>
    </AppShell>
  );
}
