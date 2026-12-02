import type { ExplorerRecommendation } from "@/components/explorer/types";
import { ChevronIcon } from "@/components/dashboard/icons";

export function AlternativeFixes({
  recommendation,
}: {
  recommendation: ExplorerRecommendation;
}) {
  const alternatives = (recommendation.alternatives ?? []).filter(
    (alt) => alt.confidence > 0.70,
  );

  if (alternatives.length === 0) {
    return null;
  }

  return (
    <details className="group rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <summary className="flex cursor-pointer list-none items-center justify-between">
        <div className="flex items-center gap-2">
          <ChevronIcon className="size-4 text-slate-500 transition group-open:rotate-90" />
          <h2 className="text-sm font-semibold text-white">Alternative Fixes</h2>
        </div>
        <span className="text-[10px] uppercase tracking-wide text-slate-500">
          Optional · {alternatives.length}
        </span>
      </summary>

      <div className="mt-4 space-y-2">
        {alternatives.map((alt) => (
          <div
            key={`${alt.title}-${alt.location}`}
            className="flex items-center justify-between gap-3 rounded-2xl border border-white/5 bg-slate-950/60 p-3"
          >
            <div className="min-w-0">
              <div className="truncate text-xs font-medium text-slate-200">
                {alt.title}
              </div>
              <div className="mt-1 truncate font-mono text-[10px] text-slate-500">
                {alt.location}
              </div>
            </div>
            <span className="shrink-0 text-xs font-semibold text-slate-300">
              {Math.round(alt.confidence * 100)}%
            </span>
          </div>
        ))}
      </div>
    </details>
  );
}
