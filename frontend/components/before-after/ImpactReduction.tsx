export function ImpactReduction({
  before,
  after,
  prevented,
}: {
  before: number;
  after: number;
  prevented: number;
}) {
  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <h2 className="text-sm font-semibold text-white">Impact Reduction</h2>
      <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
        Customer failures prevented before vs after remediation.
      </p>

      <div className="mt-4 grid gap-2 sm:grid-cols-3">
        <div className="rounded-2xl border border-white/5 bg-slate-950/60 p-4 text-center">
          <div className="text-2xl font-semibold text-slate-500">{before}</div>
          <div className="mt-1 text-[10px] uppercase tracking-wide text-slate-500">
            Before
          </div>
        </div>
        <div className="rounded-2xl border border-white/5 bg-slate-950/60 p-4 text-center">
          <div className="text-2xl font-semibold text-slate-300">{after}</div>
          <div className="mt-1 text-[10px] uppercase tracking-wide text-slate-500">
            After
          </div>
        </div>
        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4 text-center">
          <div className="text-2xl font-semibold text-emerald-300">{prevented}</div>
          <div className="mt-1 text-[10px] uppercase tracking-wide text-emerald-400/80">
            Prevented
          </div>
        </div>
      </div>
    </section>
  );
}
