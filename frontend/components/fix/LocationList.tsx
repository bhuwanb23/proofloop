import type { ExplorerRecommendation } from "@/components/explorer/types";
import { LayersIcon } from "@/components/dashboard/icons";

export function LocationList({
  recommendation,
}: {
  recommendation: ExplorerRecommendation;
}) {
  const candidates =
    recommendation.locations && recommendation.locations.length > 0
      ? recommendation.locations
      : [
          {
            location: recommendation.location,
            confidence: recommendation.location_confidence ?? recommendation.confidence,
            reason: "Primary candidate location.",
          },
        ];

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <LayersIcon className="size-4 text-slate-400" />
        <h2 className="text-sm font-semibold text-white">Suggested Location</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-slate-500">
          Top {Math.min(3, candidates.length)} candidates
        </span>
      </div>

      <div className="mt-4 space-y-2">
        {candidates.slice(0, 3).map((candidate, index) => (
          <div
            key={candidate.location}
            className="rounded-2xl border border-white/5 bg-slate-950/60 p-4"
          >
            <div className="flex items-start justify-between gap-3">
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <span className="grid size-6 place-items-center rounded-lg border border-white/5 bg-white/[0.03] text-[10px] text-slate-500">
                    {index + 1}
                  </span>
                  <span className="truncate font-mono text-xs text-slate-200">
                    {candidate.location}
                  </span>
                </div>
                <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
                  {candidate.reason}
                </p>
              </div>
              <div className="shrink-0 text-right">
                <div className="text-sm font-semibold text-emerald-300">
                  {Math.round(candidate.confidence * 100)}%
                </div>
                <div className="text-[10px] uppercase tracking-wide text-slate-600">
                  location
                </div>
              </div>
            </div>
            <div className="mt-3 h-1 overflow-hidden rounded-full bg-white/5">
              <div
                className="h-full rounded-full bg-gradient-to-r from-blue-500 to-emerald-400"
                style={{ width: `${Math.round(candidate.confidence * 100)}%` }}
              />
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
