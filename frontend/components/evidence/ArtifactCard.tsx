import type { ExplorerEvidence } from "@/components/explorer/types";
import { formatValue } from "@/components/evidence/format";
import { ShieldIcon } from "@/components/dashboard/icons";

const PREFERRED_KEYS = [
  "policy_version",
  "active_version",
  "claimed_version",
  "effective_date",
  "policy_status",
  "found",
  "refund_id",
  "status",
  "modified_file",
  "claimed_file",
  "receipt_id",
];

export function ArtifactCard({ evidence }: { evidence: ExplorerEvidence }) {
  const details = evidence.artifact.details ?? {};
  const entries = PREFERRED_KEYS.filter((key) => key in details).map((key) => ({
    key,
    value: details[key],
  }));
  const fallback = Object.entries(details)
    .slice(0, 6)
    .map(([key, value]) => ({ key, value }));
  const visible = entries.length > 0 ? entries : fallback;

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <ShieldIcon className="size-4 text-emerald-300" />
        <h2 className="text-sm font-semibold text-white">Reality Artifact</h2>
        <span className="ml-auto rounded-full border border-emerald-500/20 bg-emerald-500/10 px-2 py-1 text-[10px] uppercase tracking-wide text-emerald-300">
          Source of truth
        </span>
      </div>

      <div className="mt-4 flex flex-wrap items-center gap-2">
        <span className="rounded-lg border border-white/5 bg-slate-950 px-2.5 py-1 font-mono text-[11px] text-slate-300">
          {evidence.artifact.artifact_type}
        </span>
        <span className="rounded-lg border border-white/5 bg-slate-950 px-2.5 py-1 font-mono text-[11px] text-slate-300">
          status: {evidence.artifact.status}
        </span>
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-3">
        {visible.map((entry) => (
          <div
            key={entry.key}
            className="rounded-xl border border-white/5 bg-slate-950/60 px-3 py-2"
          >
            <div className="truncate text-[10px] uppercase tracking-wide text-slate-500">
              {entry.key.replaceAll("_", " ")}
            </div>
            <div className="mt-1 truncate font-mono text-[11px] text-slate-200">
              {formatValue(entry.value)}
            </div>
          </div>
        ))}
      </div>

      <p className="mt-3 text-[11px] leading-relaxed text-slate-500">
        This artifact was retrieved from the system of record, not inferred from
        model output.
      </p>
    </section>
  );
}
