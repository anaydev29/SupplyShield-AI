"use client";

interface DemoDataBadgeProps {
  label?: string;
}

export function DemoDataBadge({ label = "DEMO DATA" }: DemoDataBadgeProps) {
  return (
    <span
      title="Synthetic demo records shown. Real dispatch requires verified partner confirmation and human approval."
      className="inline-flex items-center gap-1.5 rounded-full border border-amber-600/35 bg-amber-500/15 px-2.5 py-0.5 text-[11px] font-semibold tracking-wide text-amber-800 dark:border-amber-500/40 dark:bg-amber-500/15 dark:text-amber-300"
    >
      <span className="h-1.5 w-1.5 rounded-full bg-amber-600 dark:bg-amber-400" />
      {label}
    </span>
  );
}
