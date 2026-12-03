export function VerificationSuccess({
  beforePassRate,
  afterPassRate,
  status,
}: {
  beforePassRate: number;
  afterPassRate: number;
  status: string;
}) {
  const improved = afterPassRate > beforePassRate;
  const accuracy = Math.round((afterPassRate - beforePassRate) * 100);

  return (
    <section className="rounded-3xl border border-emerald-500/15 bg-emerald-500/[0.03] p-5 sm:p-6">
      <h2 className="text-sm font-semibold text-white">Verification Success</h2>
      <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
        ProofLoop verification accuracy before and after the fix.
      </p>

      <div className="mt-4 grid gap-2 sm:grid-cols-2">
        <div className="rounded-2xl border border-white/5 bg-slate-950/60 p-4">
          <div className="text-[10px] uppercase tracking-wide text-slate-500">Before</div>
          <div className="mt-2 text-3xl font-semibold text-slate-300">{Math.round(beforePassRate * 100)}%</div>
          <div className="mt-1 text-[11px] text-slate-500">
            PASS: {Math.round((1 - beforePassRate) * 100)}% · FAIL: {Math.round(beforePassRate * 100)}%
          </div>
        </div>
        <div className="rounded-2xl border border-emerald-500/20 bg-emerald-500/10 p-4">
          <div className="text-[10px] uppercase tracking-wide text-emerald-400/80">After</div>
          <div className="mt-2 text-3xl font-semibold text-emerald-300">{Math.round(afterPassRate * 100)}%</div>
          <div className="mt-1 text-[11px] text-slate-500">
            PASS: {Math.round(afterPassRate * 100)}% · FAIL: {Math.round((1 - afterPassRate) * 100)}%
          </div>
        </div>
      </div>

      <div className="mt-4 flex items-center justify-between rounded-xl border border-white/5 bg-slate-950/60 p-3 text-[11px] text-slate-400">
        <span>Result</span>
        <span className={`font-semibold ${improved ? "text-emerald-300" : "text-slate-300"}`}>
          {improved ? "Verification Accuracy Improved" : "Verification Unchanged"}
        </span>
      </div>
      <p className="mt-3 text-[10px] text-slate-500">
        Accuracy delta: {accuracy > 0 ? `+` : ""}
        {accuracy} percentage points.
      </p>
      {status && <div className="mt-2 text-[10px] uppercase tracking-wide text-slate-600">Outcome {status}</div>}
    </section>
  );
}
