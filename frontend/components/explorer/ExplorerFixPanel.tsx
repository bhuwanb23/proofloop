import Link from "next/link";

import type { ExplorerRecommendation } from "@/components/explorer/types";
import { ArrowRightIcon, CheckIcon, WrenchIcon } from "@/components/dashboard/icons";

export function ExplorerFixPanel({
  recommendation,
  clusterId,
}: {
  recommendation: ExplorerRecommendation;
  clusterId: string;
}) {
  return (
    <section className="rounded-3xl border border-blue-500/10 bg-gradient-to-br from-blue-950/20 via-slate-950 to-slate-950 p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <WrenchIcon className="size-4 text-blue-300" />
        <h2 className="text-sm font-semibold text-white">Recommended Fix</h2>
        <span className="ml-auto rounded-full border border-blue-500/20 bg-blue-500/10 px-2 py-1 text-[10px] font-semibold uppercase tracking-wide text-blue-300">
          {recommendation.priority}
        </span>
      </div>

      <p className="mt-3 text-[15px] font-medium leading-snug text-white">
        {recommendation.title}
      </p>

      <div className="mt-3 flex flex-wrap items-center gap-2 text-[11px]">
        <span className="rounded-md border border-white/5 bg-slate-950 px-2 py-1 font-mono text-slate-300">
          {recommendation.location}
        </span>
        <span className="text-slate-500">
          {Math.round(recommendation.confidence * 100)}% confidence
        </span>
      </div>

      <div className="mt-4 overflow-hidden rounded-2xl border border-white/5 bg-slate-950">
        <div className="border-b border-white/5 px-3 py-2 text-[10px] uppercase tracking-[0.16em] text-slate-500">
          Suggested patch
        </div>
        <pre className="overflow-x-auto p-3 text-[11px] leading-relaxed text-slate-300">
          {recommendation.patch_preview}
        </pre>
      </div>

      <div className="mt-3 grid gap-1.5">
        {recommendation.verification_steps.map((step) => (
          <div key={step} className="flex items-start gap-2 text-[11px] text-slate-400">
            <CheckIcon className="mt-0.5 size-3 shrink-0 text-emerald-400" />
            <span>{step}</span>
          </div>
        ))}
      </div>

      <Link
        href={`/fixes/${encodeURIComponent(clusterId)}`}
        className="mt-4 inline-flex items-center gap-2 rounded-xl bg-blue-500 px-3 py-2 text-xs font-semibold text-white shadow-lg shadow-blue-500/20 transition hover:bg-blue-400"
      >
        View full remediation
        <ArrowRightIcon className="size-3.5" />
      </Link>
    </section>
  );
}
