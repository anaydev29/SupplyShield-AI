"use client";

interface TempSparklineProps {
  values: number[];
  thresholdC?: number;
  label?: string;
}

export function TempSparkline({
  values,
  thresholdC = 13.0,
  label = "Cargo Temperature History",
}: TempSparklineProps) {
  const width = 320;
  const height = 84;
  const pad = 10;
  const minV = Math.min(...values, thresholdC) - 1;
  const maxV = Math.max(...values, thresholdC) + 1;
  const range = Math.max(1, maxV - minV);

  const toX = (idx: number) =>
    pad + (idx / Math.max(1, values.length - 1)) * (width - pad * 2);
  const toY = (v: number) =>
    height - pad - ((v - minV) / range) * (height - pad * 2);

  const linePath = values
    .map((v, i) => `${i === 0 ? "M" : "L"}${toX(i).toFixed(1)},${toY(v).toFixed(1)}`)
    .join(" ");
  const threshY = toY(thresholdC);
  const latest = values[values.length - 1] ?? 0;
  const breached = latest > thresholdC;

  return (
    <div className="agri-card rounded-xl p-3.5 shadow-sm">
      <div className="mb-1.5 flex items-center justify-between text-xs">
        <span className="font-semibold agri-text-primary">{label}</span>
        <span
          className={
            breached
              ? "font-semibold text-red-700 dark:text-red-400"
              : "font-semibold text-emerald-700 dark:text-emerald-400"
          }
        >
          Latest: {latest.toFixed(1)}°C (Max {thresholdC.toFixed(0)}°C)
        </span>
      </div>
      <svg viewBox={`0 0 ${width} ${height}`} className="h-20 w-full overflow-visible">
        <line
          x1={pad}
          y1={threshY}
          x2={width - pad}
          y2={threshY}
          stroke="#d97706"
          strokeDasharray="4 4"
          strokeWidth={1.3}
        />
        <path
          d={linePath}
          fill="none"
          stroke={breached ? "#dc2626" : "#15803d"}
          strokeWidth={2.6}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        {values.length > 0 ? (
          <circle
            cx={toX(values.length - 1)}
            cy={toY(latest)}
            r={4}
            fill={breached ? "#dc2626" : "#15803d"}
          />
        ) : null}
      </svg>
    </div>
  );
}
