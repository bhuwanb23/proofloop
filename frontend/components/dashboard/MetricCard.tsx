import type { ReactNode } from "react";

export function MetricCard({
  label,
  value,
  hint,
  icon,
  accent = "text-slate-200",
}: {
  label: string;
  value: ReactNode;
  hint?: string;
  icon?: ReactNode;
  accent?: string;
}) {
  return (
    <div className="group rounded-2xl border border-white/5 bg-white/[0.025] p-4 transition hover:border-white/10 hover:bg-white/[0.04]">
      <div className="flex items-center justify-between">
        <span className="text-[11px] uppercase tracking-[0.16em] text-slate-500">
          {label}
        </span>
        {icon && <span className="text-slate-500 group-hover:text-slate-400">{icon}</span>}
      </div>
      <div className={`mt-3 text-2xl font-semibold tracking-tight ${accent}`}>
        {value}
      </div>
      {hint && <div className="mt-1 text-[11px] text-slate-500">{hint}</div>}
    </div>
  );
}
