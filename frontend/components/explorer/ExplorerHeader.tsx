import Link from "next/link";

import { severityTone } from "@/components/dashboard/types";
import type { ExplorerCluster } from "@/components/explorer/types";
import { AlertIcon, ArrowRightIcon, ClockIcon } from "@/components/dashboard/icons";

export function ExplorerHeader({
  cluster,
  firstSeen,
  lastSeen,
  confidence,
}: {
  cluster: ExplorerCluster;
  firstSeen: string;
  lastSeen: string;
  confidence: number;
}) {
  const tone = severityTone(cluster.severity);

  return (
    <section className={`relative overflow-hidden rounded-3xl border border-white/5 bg-slate-900/40 p-6 sm:p-8 ${tone.glow}`}>
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-white/20 to-transparent" />
      <Link
        href="/"
        className="inline-flex items-center gap-1.5 text-[11px] font-medium text-slate-400 transition hover:text-slate-200"
      >
        <ArrowRightIcon className="size-3 rotate-180" />
        Back to dashboard
      </Link>

      <div className="mt-5 flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.2em] text-slate-400">
            <AlertIcon className={`size-4 ${tone.text}`} />
            Failure mode
          </div>
          <h1 className="mt-2 text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            {cluster.name}
          </h1>
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs">
            <span className={`rounded-full border px-3 py-1 font-semibold ${tone.badge}`}>
              {cluster.severity}
            </span>
            <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1 text-slate-300">
              {cluster.affected_entities.toLocaleString()} affected
            </span>
            <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1 text-slate-300">
              {Math.round(confidence * 100)}% confidence
            </span>
            <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-emerald-300">
              <span className="size-1.5 rounded-full bg-emerald-400" />
              Active
            </span>
          </div>
        </div>

        <div className="flex flex-wrap gap-4 text-[11px] text-slate-400">
          <div className="rounded-xl border border-white/5 bg-white/[0.02] px-3 py-2">
            <div className="text-[10px] uppercase tracking-wide text-slate-500">First seen</div>
            <div className="mt-1 flex items-center gap-1.5 text-slate-200">
              <ClockIcon className="size-3" />
              {firstSeen}
            </div>
          </div>
          <div className="rounded-xl border border-white/5 bg-white/[0.02] px-3 py-2">
            <div className="text-[10px] uppercase tracking-wide text-slate-500">Last seen</div>
            <div className="mt-1 flex items-center gap-1.5 text-slate-200">
              <ClockIcon className="size-3" />
              {lastSeen}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
