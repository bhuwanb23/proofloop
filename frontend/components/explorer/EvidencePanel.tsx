import Link from "next/link";

import type { ExplorerEvidence } from "@/components/explorer/types";
import { ArrowRightIcon, CheckIcon, CopyIcon } from "@/components/dashboard/icons";

function display(value: unknown) {
  if (value === null || value === undefined) return "None";
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

export function EvidencePanel({
  evidence,
  clusterId,
}: {
  evidence: ExplorerEvidence;
  clusterId: string;
}) {
  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <CheckIcon className="size-4 text-emerald-300" />
        <h2 className="text-sm font-semibold text-white">Evidence</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-emerald-400/80">
          {Math.round(evidence.confidence * 100)}% confidence
        </span>
      </div>

      <div className="mt-4 grid gap-3 lg:grid-cols-3">
        <div className="rounded-2xl border border-white/5 bg-slate-950/60 p-4">
          <div className="text-[10px] uppercase tracking-[0.16em] text-slate-500">Claim</div>
          <p className="mt-2 text-sm leading-relaxed text-slate-200">
            {evidence.claim.statement || "No claim captured."}
          </p>
          <div className="mt-2 text-[10px] text-slate-500">Source: {evidence.claim.source}</div>
        </div>

        <div className="rounded-2xl border border-white/5 bg-slate-950/60 p-4">
          <div className="text-[10px] uppercase tracking-[0.16em] text-slate-500">Artifact</div>
          <p className="mt-2 text-sm leading-relaxed text-slate-200">
            {evidence.artifact.artifact_type} · {evidence.artifact.status}
          </p>
          <div className="mt-2 text-[10px] text-slate-500">
            Retrieved from reality, not the claim.
          </div>
        </div>

        <div className="rounded-2xl border border-blue-500/15 bg-blue-500/[0.04] p-4">
          <div className="text-[10px] uppercase tracking-[0.16em] text-blue-300">Diff</div>
          <div className="mt-2 space-y-1 text-xs">
            <div className="flex items-center justify-between gap-3">
              <span className="text-slate-500">Expected</span>
              <span className="font-mono text-slate-200">{display(evidence.diff.expected)}</span>
            </div>
            <div className="flex items-center justify-between gap-3">
              <span className="text-slate-500">Actual</span>
              <span className="font-mono text-slate-200">{display(evidence.diff.actual)}</span>
            </div>
          </div>
          <p className="mt-3 text-[11px] leading-relaxed text-slate-400">
            {evidence.diff.difference}
          </p>
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between gap-3 rounded-2xl border border-white/5 bg-slate-950/60 p-3 text-[11px] text-slate-400">
        <div className="flex items-start gap-2">
          <CopyIcon className="mt-0.5 size-3 shrink-0 text-slate-500" />
          {evidence.summary}
        </div>
        <Link
          href={`/evidence/${encodeURIComponent(clusterId)}`}
          className="inline-flex shrink-0 items-center gap-1 rounded-lg border border-white/10 px-2.5 py-1.5 font-medium text-slate-300 transition hover:bg-white/5"
        >
          View evidence
          <ArrowRightIcon className="size-3" />
        </Link>
      </div>
    </section>
  );
}
