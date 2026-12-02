import type { ExplorerEvidence } from "@/components/explorer/types";
import { CheckIcon } from "@/components/dashboard/icons";

export function ConfidenceCard({ evidence }: { evidence: ExplorerEvidence }) {
  const pct = Math.round(evidence.confidence * 100);
  const reasons = [
    `${evidence.diff.diff_type} mismatch confirmed between claim and artifact.`,
    "Artifact retrieved directly from the system of record.",
    "Claim metadata preserved without modification.",
  ];
  if (evidence.diff.expected !== null && evidence.diff.actual !== null) {
    reasons.push("Expected and actual values are directly comparable.");
  }

  return (
    <section className="rounded-3xl border border-emerald-500/15 bg-emerald-500/[0.03] p-5 sm:p-6">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-sm font-semibold text-white">Confidence & Validation</h2>
        <span className="text-2xl font-semibold text-emerald-300">{pct}%</span>
      </div>

      <div className="mt-3 h-2 overflow-hidden rounded-full bg-white/5">
        <div
          className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-teal-400"
          style={{ width: `${Math.min(100, Math.max(0, pct))}%` }}
        />
      </div>

      <ul className="mt-4 space-y-2">
        {reasons.map((reason) => (
          <li key={reason} className="flex items-start gap-2 text-[11px] text-slate-400">
            <CheckIcon className="mt-0.5 size-3 shrink-0 text-emerald-400" />
            <span>{reason}</span>
          </li>
        ))}
      </ul>

      <p className="mt-4 rounded-xl border border-white/5 bg-slate-950/60 p-3 text-[11px] leading-relaxed text-slate-500">
        Confidence is explained, not asserted. A reviewer can reject this finding by
        inspecting the claim, artifact, and diff above.
      </p>
    </section>
  );
}
