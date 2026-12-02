import type { ExplorerEvidence, ExplorerExample } from "@/components/explorer/types";

export function ClaimCard({
  evidence,
  example,
  timestamp,
}: {
  evidence: ExplorerEvidence;
  example?: ExplorerExample;
  timestamp: string;
}) {
  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-sm font-semibold text-white">Original Claim</h2>
        <span className="rounded-full border border-white/5 bg-white/[0.03] px-2 py-1 text-[10px] uppercase tracking-wide text-slate-500">
          Verbatim
        </span>
      </div>

      <blockquote className="mt-4 border-l-2 border-blue-500/40 pl-4 text-[15px] leading-relaxed text-slate-200">
        “{evidence.claim.statement || example?.claim_text || "No claim captured."}”
      </blockquote>

      <div className="mt-4 grid grid-cols-2 gap-2 text-[11px] sm:grid-cols-4">
        <Meta label="Source" value={evidence.claim.source || "agent"} />
        <Meta label="Claim type" value={example?.claim_type ?? "unknown"} />
        <Meta label="Timestamp" value={timestamp} />
        <Meta label="Status asserted" value="success" />
      </div>

      <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
        ProofLoop never rewrites, summarizes, or paraphrases this assertion. It is
        preserved exactly as recorded.
      </p>
    </section>
  );
}

function Meta({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-white/5 bg-slate-950/60 px-3 py-2">
      <div className="text-[10px] uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 truncate font-mono text-[11px] text-slate-300">{value}</div>
    </div>
  );
}
