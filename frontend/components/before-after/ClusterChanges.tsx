export function ClusterChanges({
  before,
  after,
  name,
}: {
  before: string;
  after: string;
  name: string;
}) {
  const reduced = before !== after;

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <h2 className="text-sm font-semibold text-white">Failure Cluster Changes</h2>
      <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
        How the monitored failure mode evolved after the fix.
      </p>

      <div className="mt-4 rounded-2xl border border-white/5 bg-slate-950/60 p-4">
        <div className="flex items-center justify-between gap-3 text-[13px]">
          <span className="text-slate-500">{name}</span>
          <span
            className={`rounded-full border px-3 py-1 text-[10px] font-semibold uppercase tracking-wide ${
              reduced
                ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-300"
                : "border-amber-500/30 bg-amber-500/10 text-amber-300"
            }`}
          >
            {reduced ? "Severity Reduced" : "Severity Unchanged"}
          </span>
        </div>

        <div className="mt-4 flex items-center gap-3">
          <span className="rounded-xl border border-red-500/20 bg-red-500/10 px-3 py-2 text-sm font-semibold text-red-300">
            {before}
          </span>
          <span className="text-xs text-slate-500">to</span>
          <span className="rounded-xl border border-yellow-500/20 bg-yellow-500/10 px-3 py-2 text-sm font-semibold text-yellow-300">
            {after}
          </span>
        </div>
      </div>
    </section>
  );
}
