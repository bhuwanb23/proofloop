import Link from "next/link";

import type { Cluster } from "@/components/dashboard/types";
import { severityTone } from "@/components/dashboard/types";
import { ChevronIcon, LayersIcon } from "@/components/dashboard/icons";

export function ClusterList({ clusters }: { clusters: Cluster[] }) {
  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <LayersIcon className="size-4 text-slate-400" />
          <h2 className="text-sm font-semibold text-white">Top Failure Clusters</h2>
        </div>
        <span className="text-[11px] text-slate-500">{clusters.length} active</span>
      </div>

      <ul className="mt-4 space-y-2">
        {clusters.length === 0 && (
          <li className="rounded-2xl border border-emerald-500/20 bg-emerald-500/5 p-4 text-sm text-emerald-300">
            No active failure modes. Reality matches claims.
          </li>
        )}
        {clusters.map((c, index) => {
          const tone = severityTone(c.severity);
          return (
            <li key={c.cluster_id}>
              <Link
                href={`/failures/${encodeURIComponent(c.cluster_id)}`}
                className="group flex items-center justify-between gap-4 rounded-2xl border border-white/5 bg-white/[0.02] p-4 transition hover:border-white/10 hover:bg-white/[0.04]"
              >
              <div className="flex min-w-0 items-center gap-3">
                <div className="grid size-9 shrink-0 place-items-center rounded-xl border border-white/5 bg-slate-950 text-xs font-semibold text-slate-400">
                  {String(index + 1).padStart(2, "0")}
                </div>
                <div className="min-w-0">
                  <div className="truncate text-sm font-medium text-white">
                    {c.name}
                  </div>
                  <div className="mt-0.5 text-[11px] text-slate-500">
                    {c.affected_entities.toLocaleString()} affected ·{" "}
                    {Math.round((c.confidence ?? 0.93) * 100)}% confidence
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-3">
                <span
                  className={`rounded-full border px-2.5 py-1 text-[10px] font-semibold uppercase tracking-wide ${tone.badge}`}
                >
                  {c.severity}
                </span>
                <ChevronIcon className="size-4 text-slate-600 transition group-hover:translate-x-0.5 group-hover:text-slate-300" />
              </div>
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
