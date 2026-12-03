import { ArrowRightIcon } from "@/components/dashboard/icons";

export function BeforeAfterHero({
  clusterName,
  before,
  after,
  improvement,
  prevented,
  status,
}: {
  clusterName: string;
  before: number;
  after: number;
  improvement: number;
  prevented: number;
  status: string;
}) {
  const verified = status === "RESOLVED" || status === "IMPROVED";

  return (
    <section className="relative overflow-hidden rounded-3xl border border-emerald-500/20 bg-gradient-to-br from-emerald-950/60 via-slate-950 to-slate-950 p-6 sm:p-8">
      <div className="pointer-events-none absolute -right-24 -top-24 size-64 rounded-full bg-emerald-500/10 blur-3xl" />
      <div className="relative flex flex-col items-center text-center">
        <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1.5 text-[11px] font-semibold uppercase tracking-[0.18em] text-emerald-300">
          {verified ? "✅ FIX VERIFIED" : status === "REGRESSED" ? "❌ FIX REGRESSED" : "⚠️ FIX NOT VERIFIED"}
        </div>

        <h1 className="mt-4 text-3xl font-semibold tracking-tight text-white sm:text-5xl">
          {clusterName} Reduced
        </h1>

        <div className="mt-6 flex items-end gap-3 sm:gap-5">
          <div className="text-center">
            <div className="text-5xl font-semibold tracking-tight text-slate-400 sm:text-7xl">
              {before}
            </div>
            <div className="mt-1 text-[11px] uppercase tracking-wide text-slate-500">
              Before
            </div>
          </div>
          <ArrowRightIcon className="mb-4 size-6 text-emerald-300 sm:size-8" />
          <div className="text-center">
            <div className="text-5xl font-semibold tracking-tight text-white sm:text-7xl">
              {after}
            </div>
            <div className="mt-1 text-[11px] uppercase tracking-wide text-slate-500">
              After
            </div>
          </div>
        </div>

        <div className="mt-6 flex flex-wrap items-center justify-center gap-2 text-[11px] text-slate-400">
          <span className="rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1.5 font-semibold text-emerald-300">
            {improvement.toFixed(1)}% Improvement
          </span>
          <span className="rounded-full border border-white/5 bg-white/[0.03] px-3 py-1.5 text-slate-300">
            {prevented.toLocaleString()} Customer Failures Prevented
          </span>
        </div>
      </div>
    </section>
  );
}
