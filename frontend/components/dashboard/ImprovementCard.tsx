import type { ReverifyReport } from "@/components/dashboard/types";
import { ArrowRightIcon, CurveIcon } from "@/components/dashboard/icons";

export function ImprovementCard({
  report,
  href,
}: {
  report?: ReverifyReport;
  href?: string;
}) {
  const before = report?.before_count ?? 386;
  const after = report?.after_count ?? 16;
  const percent = report?.improvement_percent ?? 95.8;
  const pct = Math.max(0, Math.min(100, percent));

  return (
    <section className="relative overflow-hidden rounded-3xl border border-emerald-500/15 bg-gradient-to-br from-emerald-950/40 via-slate-950 to-slate-950 p-5 sm:p-6">
      <div className="pointer-events-none absolute -bottom-20 -right-10 size-52 rounded-full bg-emerald-500/10 blur-3xl" />

      <div className="relative flex items-center gap-2">
        <CurveIcon className="size-4 text-emerald-300" />
        <h2 className="text-sm font-semibold text-white">Reverification Impact</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-emerald-400/80">
          {report?.status ?? "IMPROVED"}
        </span>
      </div>

      <div className="relative mt-5 flex items-end justify-center gap-3">
        <div className="text-2xl font-semibold text-slate-500 line-through decoration-slate-600">
          {before}
        </div>
        <ArrowRightIcon className="mb-1.5 size-4 text-slate-500" />
        <div className="text-5xl font-semibold tracking-tight text-white">
          {after}
        </div>
        <div className="mb-1 text-xs text-slate-500">customers</div>
      </div>

      <div className="relative mt-5">
        <div className="flex items-center justify-between text-[11px] text-slate-400">
          <span className="font-medium text-emerald-300">
            {percent}% improvement
          </span>
          <span>{report?.severity_before ?? "Critical"} → {report?.severity_after ?? "Medium"}</span>
        </div>
        <div className="mt-2 h-2 overflow-hidden rounded-full bg-white/5">
          <div
            className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-teal-400"
            style={{ width: `${pct}%` }}
          />
        </div>
        <p className="mt-3 text-[11px] leading-relaxed text-slate-400">
          {report?.executive_summary ??
            `${before - after} customer-facing failures prevented.`}
        </p>
      </div>

      {href && (
        <a
          href={href}
          className="mt-4 inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-3 py-2 text-xs font-semibold text-slate-950 transition hover:bg-emerald-400"
        >
          View before/after
          <ArrowRightIcon className="size-3.5" />
        </a>
      )}
    </section>
  );
}
