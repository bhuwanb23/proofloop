import type { ExplorerEvidence } from "@/components/explorer/types";
import { formatValue } from "@/components/evidence/format";
import { ArrowRightIcon } from "@/components/dashboard/icons";

export function DiffCard({ evidence }: { evidence: ExplorerEvidence }) {
  return (
    <section className="rounded-3xl border border-blue-500/15 bg-blue-500/[0.03] p-5 sm:p-6">
      <div className="flex items-center justify-between gap-3">
        <h2 className="text-sm font-semibold text-white">Difference Analysis</h2>
        <span className="rounded-full border border-blue-500/20 bg-blue-500/10 px-2 py-1 text-[10px] uppercase tracking-wide text-blue-300">
          {evidence.diff.diff_type} diff
        </span>
      </div>

      <div className="mt-5 grid items-center gap-3 sm:grid-cols-[1fr_auto_1fr]">
        <div className="rounded-2xl border border-red-500/20 bg-red-500/[0.06] p-4">
          <div className="text-[10px] uppercase tracking-[0.16em] text-red-300">
            Expected
          </div>
          <div className="mt-2 break-all font-mono text-lg text-red-200">
            {formatValue(evidence.diff.expected)}
          </div>
        </div>

        <div className="grid place-items-center">
          <ArrowRightIcon className="size-5 rotate-90 text-slate-500 sm:rotate-0" />
        </div>

        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/[0.06] p-4">
          <div className="text-[10px] uppercase tracking-[0.16em] text-emerald-300">
            Actual
          </div>
          <div className="mt-2 break-all font-mono text-lg text-emerald-200">
            {formatValue(evidence.diff.actual)}
          </div>
        </div>
      </div>

      <div className="mt-4 rounded-2xl border border-white/5 bg-slate-950/60 p-4">
        <div className="text-[10px] uppercase tracking-[0.16em] text-slate-500">
          Difference
        </div>
        <p className="mt-1.5 text-sm text-slate-200">{evidence.diff.difference}</p>
      </div>
    </section>
  );
}
