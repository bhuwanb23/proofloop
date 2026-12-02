import Link from "next/link";

import { severityTone } from "@/components/dashboard/types";
import type { ExplorerCluster, ExplorerEvidence } from "@/components/explorer/types";
import { AlertIcon, ArrowRightIcon } from "@/components/dashboard/icons";

export function EvidenceViewerHeader({
  cluster,
  evidence,
  failureId,
}: {
  cluster: ExplorerCluster;
  evidence: ExplorerEvidence;
  failureId: string;
}) {
  const tone = severityTone(cluster.severity);

  return (
    <section className="rounded-3xl border border-white/5 bg-slate-900/40 p-6 sm:p-8">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Link
            href={`/failures/${encodeURIComponent(cluster.cluster_id)}`}
            className="inline-flex items-center gap-1.5 text-[11px] font-medium text-slate-400 transition hover:text-slate-200"
          >
            <ArrowRightIcon className="size-3 rotate-180" />
            Back to explorer
          </Link>
          <span className="text-slate-700">/</span>
          <Link
            href="/"
            className="text-[11px] font-medium text-slate-500 transition hover:text-slate-300"
          >
            Dashboard
          </Link>
        </div>
        <span className="rounded-full border border-white/5 bg-white/[0.03] px-2.5 py-1 text-[10px] uppercase tracking-wide text-slate-500">
          Failure ID: {failureId.split(":").slice(-1)[0]}
        </span>
      </div>

      <div className="mt-5 flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.2em] text-slate-400">
            <AlertIcon className={`size-4 ${tone.text}`} />
            Evidence
          </div>
          <h1 className="mt-2 text-4xl font-semibold tracking-tight text-white sm:text-5xl">
            {cluster.name}
          </h1>
          <p className="mt-3 max-w-2xl text-sm leading-relaxed text-slate-400">
            {evidence.summary}
          </p>
        </div>

        <div className="flex flex-wrap gap-2 text-[11px]">
          <span className={`rounded-full border px-3 py-1.5 font-semibold ${tone.badge}`}>
            {cluster.severity}
          </span>
          <span className="rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1.5 text-emerald-300">
            {Math.round(evidence.confidence * 100)}% confidence
          </span>
          <span className="rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-slate-300">
            {cluster.affected_entities.toLocaleString()} affected
          </span>
          <Link
            href={`/fixes/${encodeURIComponent(cluster.cluster_id)}`}
            className="inline-flex items-center gap-1.5 rounded-full bg-blue-500 px-3 py-1.5 font-semibold text-white transition hover:bg-blue-400"
          >
            View fix
            <ArrowRightIcon className="size-3" />
          </Link>
        </div>
      </div>
    </section>
  );
}
