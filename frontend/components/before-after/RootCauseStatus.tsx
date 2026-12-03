export function RootCauseStatus({
  status,
  name,
}: {
  status: string;
  name: string;
}) {
  const mitigated = status === "RESOLVED" || status === "IMPROVED";

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <h2 className="text-sm font-semibold text-white">Root Cause Status</h2>
      <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
        Did the identified cause actually change after remediation?
      </p>

      <div className="mt-4 rounded-2xl border border-white/5 bg-slate-950/60 p-4 text-[13px] text-slate-300">
        {mitigated ? (
          <span className="font-semibold text-emerald-300">✅ Root Cause Mitigated</span>
        ) : (
          <span className="font-semibold text-amber-300">⚠️ Root Cause Status Unchanged</span>
        )}
        <div className="mt-2 text-[11px] text-slate-500">
          {name} · outcome evaluated after reverification.
        </div>
      </div>
    </section>
  );
}
