import { AppShell } from "@/components/AppShell";
import { DEMO_AUDIT_LOGS } from "@/lib/demo-data";

export default function AuditPage() {
  return (
    <AppShell>
      <div className="mb-4">
        <h1 className="text-lg font-semibold text-white">Immutable Audit Logs</h1>
        <p className="text-xs text-slate-400">
          Organization-scoped trail of telemetry anomalies, agent executions, approvals, and auth
          events
        </p>
      </div>

      <div className="overflow-x-auto rounded-xl border border-slate-800 bg-[#111a2c] p-4">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-[11px] text-slate-400">
              <th className="pb-2.5 font-medium">Timestamp</th>
              <th className="pb-2.5 font-medium">Actor</th>
              <th className="pb-2.5 font-medium">Action</th>
              <th className="pb-2.5 font-medium">Entity</th>
              <th className="pb-2.5 font-medium">Details</th>
            </tr>
          </thead>
          <tbody>
            {DEMO_AUDIT_LOGS.map((entry) => (
              <tr key={entry.id} className="border-b border-slate-800/60">
                <td className="py-3 font-mono text-[11px] text-slate-400">{entry.timestamp}</td>
                <td className="py-3 text-slate-200">{entry.actor}</td>
                <td className="py-3">
                  <span className="rounded bg-slate-800 px-2 py-0.5 font-mono text-[11px] text-emerald-300">
                    {entry.action}
                  </span>
                </td>
                <td className="py-3 font-medium text-white">{entry.entity}</td>
                <td className="py-3 text-slate-300">{entry.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </AppShell>
  );
}
