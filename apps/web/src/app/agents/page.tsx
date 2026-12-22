import { CheckCircle2, PauseCircle } from "lucide-react";
import { AppShell } from "@/components/AppShell";
import { DEMO_AGENT_TRACE } from "@/lib/demo-data";

export default function AgentsPage() {
  return (
    <AppShell>
      <div className="mb-4">
        <h1 className="text-lg font-semibold text-white">
          LangGraph Multi-Agent Orchestrator (MVP 6 Agents + HITL Gate)
        </h1>
        <p className="text-xs text-slate-400">
          Execution trace for Case #RC-1042 showing deterministic tools, grounding validation, and
          interrupt checkpoint
        </p>
      </div>

      <div className="flex flex-col gap-3">
        {DEMO_AGENT_TRACE.map((step) => {
          const paused = step.status === "paused";
          return (
            <div
              key={step.agentName}
              className={`flex flex-wrap items-center justify-between gap-3 rounded-xl border p-4 ${
                paused
                  ? "border-amber-500/50 bg-amber-500/10"
                  : "border-slate-800 bg-[#111a2c]"
              }`}
            >
              <div className="flex items-start gap-3">
                {paused ? (
                  <PauseCircle className="mt-0.5 h-5 w-5 text-amber-400" />
                ) : (
                  <CheckCircle2 className="mt-0.5 h-5 w-5 text-emerald-400" />
                )}
                <div>
                  <h2 className="text-sm font-semibold text-white">{step.roleLabel}</h2>
                  <p className="text-xs text-slate-300">{step.detail}</p>
                  <p className="mt-0.5 font-mono text-[10px] text-slate-500">{step.agentName}</p>
                </div>
              </div>
              <div className="text-right">
                <span
                  className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-semibold uppercase ${
                    paused
                      ? "bg-amber-500/20 text-amber-300"
                      : "bg-emerald-500/15 text-emerald-300"
                  }`}
                >
                  {step.status}
                </span>
                <p className="mt-1 text-[11px] text-slate-400">{step.latencyMs} ms</p>
              </div>
            </div>
          );
        })}
      </div>
    </AppShell>
  );
}
