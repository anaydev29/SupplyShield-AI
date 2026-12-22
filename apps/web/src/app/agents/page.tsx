import { CheckCircle2, PauseCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { DEMO_AGENT_TRACE } from "@/lib/demo-data";

export default function AgentsPage() {
  return (
    <AppShell>
      <div className="mb-4">
        <h1 className="text-lg font-bold agri-text-primary">
          LangGraph Multi-Agent Orchestrator (MVP 6 Agents + HITL Gate)
        </h1>
        <p className="text-xs agri-text-secondary">
          Execution trace for Case #RC-1042 showing deterministic tools, grounding validation, and
          interrupt checkpoint
        </p>
      </div>

      <div className="agri-card mb-4 overflow-hidden rounded-2xl p-3 shadow-sm">
        <img
          src="/images/concept-overview.jpg"
          alt="SupplyShield AI 5-stage rescue overview"
          className="max-h-56 w-full rounded-xl object-contain"
        />
      </div>

      <div className="flex flex-col gap-3">
        {DEMO_AGENT_TRACE.map((step) => {
          const paused = step.status === "paused";
          return (
            <div
              key={step.agentName}
              className={`flex flex-wrap items-center justify-between gap-3 rounded-2xl border p-4 shadow-sm ${
                paused
                  ? "border-amber-600/50 bg-amber-500/12"
                  : "agri-card"
              }`}
            >
              <div className="flex items-start gap-3">
                {paused ? (
                  <PauseCircle className="mt-0.5 h-5 w-5 text-amber-600 dark:text-amber-400" />
                ) : (
                  <CheckCircle2 className="mt-0.5 h-5 w-5 text-emerald-700 dark:text-emerald-400" />
                )}
                <div>
                  <h2 className="text-sm font-semibold agri-text-primary">{step.roleLabel}</h2>
                  <p className="text-xs agri-text-secondary">{step.detail}</p>
                  <p className="mt-0.5 font-mono text-[10px] agri-text-muted">{step.agentName}</p>
                </div>
              </div>
              <div className="text-right">
                <span
                  className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-semibold uppercase ${
                    paused
                      ? "bg-amber-500/20 text-amber-800 dark:text-amber-300"
                      : "bg-emerald-500/15 text-emerald-800 dark:text-emerald-300"
                  }`}
                >
                  {step.status}
                </span>
                <p className="mt-1 text-[11px] agri-text-secondary">{step.latencyMs} ms</p>
              </div>
            </div>
          );
        })}
      </div>
    </AppShell>
  );
}
