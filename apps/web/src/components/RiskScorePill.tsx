"use client";

import type { RiskLevel } from "@/lib/types";

interface RiskScorePillProps {
  level: RiskLevel;
  score?: number;
}

const STYLES: Record<RiskLevel, string> = {
  low: "border-emerald-600/35 bg-emerald-500/15 text-emerald-800 dark:border-emerald-500/40 dark:text-emerald-300",
  medium:
    "border-amber-600/35 bg-amber-500/15 text-amber-800 dark:border-amber-500/40 dark:text-amber-300",
  high: "border-orange-600/40 bg-orange-500/15 text-orange-800 dark:border-orange-500/40 dark:text-orange-300",
  critical:
    "border-red-600/45 bg-red-500/15 text-red-800 dark:border-red-500/50 dark:bg-red-500/20 dark:text-red-300",
};

export function RiskScorePill({ level, score }: RiskScorePillProps) {
  return (
    <span
      className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-[11px] font-semibold uppercase tracking-wide ${STYLES[level]}`}
    >
      {level}
      {typeof score === "number" ? ` · ${Math.round(score)}/100` : ""}
    </span>
  );
}
