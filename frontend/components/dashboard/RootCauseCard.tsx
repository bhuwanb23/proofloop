import type { RootCause } from "@/components/dashboard/types";
import { AlertIcon } from "@/components/dashboard/icons";

export function RootCauseCard({ rootCause }: { rootCause?: RootCause }) {
  return (
    <section className="relative overflow-hidden rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="pointer-events-none absolute -right-16 -top-16 size-40 rounded-full bg-amber-400/5 blur-2xl" />

      <div className="relative flex items-center gap-2">
        <AlertIcon className="size-4 text-amber-300" />
        <h2 className="text-sm font-semibold text-white">Root Cause</h2>
        <span className="ml-auto rounded-full border border-white/5 bg-white/[0.03] px-2 py-1 text-[10px] uppercase tracking-wide text-slate-400">
          {rootCause?.label ?? "Root Cause"}
        </span>
      </div>

      <p className="relative mt-4 text-[15px] leading-relaxed text-slate-200">
        {rootCause?.description ?? "No root cause identified."}
      </p>

      {rootCause ? (
        <div className="relative mt-4 flex items-center gap-3">
          <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-white/5">
            <div
              className="h-full rounded-full bg-gradient-to-r from-amber-400 to-orange-500"
              style={{ width: `${Math.round(rootCause.confidence * 100)}%` }}
            />
          </div>
          <span className="text-[11px] font-medium text-slate-400">
            {Math.round(rootCause.confidence * 100)}% confidence
          </span>
        </div>
      ) : (
        <p className="relative mt-4 text-[11px] text-emerald-300/80">
          Nothing to explain — reality matches the claims.
        </p>
      )}
    </section>
  );
}
