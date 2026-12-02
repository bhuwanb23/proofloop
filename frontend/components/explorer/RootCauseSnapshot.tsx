import type { ExplorerRootCause } from "@/components/explorer/types";
import { AlertIcon, CheckIcon } from "@/components/dashboard/icons";

export function RootCauseSnapshot({ rootCause }: { rootCause: ExplorerRootCause }) {
  return (
    <section className="rounded-3xl border border-amber-500/10 bg-gradient-to-br from-amber-950/20 via-slate-950 to-slate-950 p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <AlertIcon className="size-4 text-amber-300" />
        <h2 className="text-sm font-semibold text-white">Root Cause</h2>
        <span className="ml-auto rounded-full border border-white/5 bg-white/[0.03] px-2 py-1 text-[10px] uppercase tracking-wide text-slate-400">
          {rootCause.label} · {Math.round(rootCause.confidence * 100)}%
        </span>
      </div>

      <p className="mt-4 text-[15px] leading-relaxed text-slate-200">
        {rootCause.description}
      </p>

      <div className="mt-4 space-y-1.5">
        {rootCause.investigation_trail.map((step) => (
          <div key={step} className="flex items-start gap-2 text-[11px] text-slate-400">
            <CheckIcon className="mt-0.5 size-3 shrink-0 text-amber-400" />
            <span>{step}</span>
          </div>
        ))}
      </div>
    </section>
  );
}
