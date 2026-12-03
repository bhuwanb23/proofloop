export function ExecutiveSummary({
  clusterName,
  before,
  after,
  prevented,
  improvement,
  severityBefore,
  severityAfter,
  summary,
}: {
  clusterName: string;
  before: number;
  after: number;
  prevented: number;
  improvement: number;
  severityBefore: string;
  severityAfter: string;
  summary?: string;
}) {
  const narrative =
    summary ??
    `${clusterName} affected ${before.toLocaleString()} customers. ProofLoop identified a stale policy resolver. The recommended fix was applied. After reverification: ${prevented.toLocaleString()} customer-facing failures were prevented. Severity dropped from ${severityBefore} to ${severityAfter}. Overall improvement: ${improvement.toFixed(1)}%.`;

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <h2 className="text-sm font-semibold text-white">Executive Summary</h2>
      <p className="mt-3 text-[12px] leading-relaxed text-slate-300">{narrative}</p>
      <p className="mt-2 text-[11px] text-slate-500">
        This is the Devpost / demo / slide-ready narrative for the fix outcome.
      </p>
    </section>
  );
}
