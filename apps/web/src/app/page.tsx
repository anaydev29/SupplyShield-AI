"use client";

import { useState } from "react";
import { AlertCircle, Thermometer, Truck } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { CorridorMap } from "@/components/CorridorMap";
import { RescueApprovalCard } from "@/components/RescueApprovalCard";
import { RiskScorePill } from "@/components/RiskScorePill";
import { SupplyChainStrip } from "@/components/SupplyChainStrip";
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
      {/* Clear 4-step agricultural supply chain visual strip */}
      <SupplyChainStrip />

      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h1 className="text-lg font-bold agri-text-primary">Active Perishable Operations</h1>
          <p className="text-xs agri-text-secondary">
            Select a shipment to inspect corridor routing, cold-chain history, and AI rescue plans
          </p>
        </div>
        <span className="inline-flex items-center gap-1.5 rounded-full border border-red-600/35 bg-red-500/15 px-3 py-1 text-xs font-semibold text-red-800 dark:text-red-300">
          <AlertCircle className="h-3.5 w-3.5" />
          {highRiskCount} Active High-Risk Alert{highRiskCount === 1 ? "" : "s"}
        </span>
      </div>

      <div className="grid gap-4 lg:grid-cols-[310px_1fr_360px]">
        {/* Left: Active Shipments */}
        <section className="agri-card flex flex-col gap-2.5 rounded-2xl p-3.5 shadow-sm">
          <h2 className="px-1 text-xs font-semibold uppercase tracking-wide agri-text-muted">
            Active Shipments ({DEMO_SHIPMENTS.length})
          </h2>
          {DEMO_SHIPMENTS.map((shp) => {
            const active = shp.id === selected.id;
            return (
              <button
                key={shp.id}
                type="button"
                onClick={() => setSelectedId(shp.id)}
                className={`rounded-xl border p-3 text-left transition ${
                  active
                    ? "border-amber-600/65 bg-amber-500/12 ring-1 ring-amber-600/25"
                    : "agri-border agri-card-muted hover:border-emerald-600/40"
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="inline-flex items-center gap-1.5 text-xs font-semibold agri-text-primary">
                    <Truck className="h-3.5 w-3.5 text-emerald-700 dark:text-emerald-400" />
                    {shp.shipmentCode}
                  </span>
                  <RiskScorePill level={shp.riskLevel} score={shp.riskScore} />
                </div>
                <p className="mt-1 text-xs agri-text-primary">
                  {shp.productName} · {shp.quantityKg.toLocaleString("en-IN")} kg
                </p>
                <p className="text-[11px] agri-text-secondary">
                  {shp.originName} → {shp.destinationName}
                </p>
                <div className="mt-2 flex items-center justify-between text-[11px]">
                  <span className="inline-flex items-center gap-1 agri-text-primary">
                    <Thermometer className="h-3 w-3 text-amber-600 dark:text-amber-400" />
                    {shp.currentTempC}°C ({shp.targetRangeC})
                  </span>
                  <span className="agri-text-secondary">{shp.etaDeltaLabel}</span>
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
            thresholdC={
              selected.productName === "Leafy Greens"
                ? 4.0
                : selected.productName === "Potatoes"
                  ? 10.0
                  : 13.0
            }
            label={`${selected.shipmentCode} · Cargo Temperature History`}
          />
          <div className="agri-card rounded-xl p-3.5 text-[11px] agri-text-secondary shadow-sm">
            <strong className="agri-text-primary">Safety & Data Notice:</strong> ML risk scores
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
