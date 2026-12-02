import type { ExplorerTimelinePoint } from "@/components/explorer/types";
import { ClockIcon } from "@/components/dashboard/icons";

export function TimelinePanel({ timeline }: { timeline: ExplorerTimelinePoint[] }) {
  const max = Math.max(1, ...timeline.map((p) => p.count));

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <ClockIcon className="size-4 text-slate-400" />
        <h2 className="text-sm font-semibold text-white">Timeline & Spread</h2>
      </div>

      <div className="mt-5 flex h-36 items-end gap-3">
        {timeline.map((point) => (
          <div key={point.label} className="flex flex-1 flex-col items-center gap-2">
            <div className="flex w-full flex-1 items-end">
              <div
                className="w-full rounded-t-lg bg-gradient-to-t from-red-500/60 to-orange-400/80"
                style={{ height: `${Math.max(8, (point.count / max) * 100)}%` }}
                title={`${point.label}: ${point.count}`}
              />
            </div>
            <div className="text-[10px] text-slate-500">{point.label}</div>
            <div className="text-[10px] font-medium text-slate-300">{point.count}</div>
          </div>
        ))}
      </div>
    </section>
  );
}
