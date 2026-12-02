import type { ExplorerRecommendation } from "@/components/explorer/types";
import { CheckIcon } from "@/components/dashboard/icons";

export function VerificationPlanCard({
  recommendation,
}: {
  recommendation: ExplorerRecommendation;
}) {
  return (
    <section className="rounded-3xl border border-emerald-500/15 bg-emerald-500/[0.03] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <CheckIcon className="size-4 text-emerald-300" />
        <h2 className="text-sm font-semibold text-white">Verification Plan</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-emerald-400/80">
          Proof after action
        </span>
      </div>

      <ol className="mt-4 space-y-3">
        {recommendation.verification_steps.map((step, index) => (
          <li key={step} className="flex items-start gap-3">
            <span className="grid size-6 shrink-0 place-items-center rounded-full border border-emerald-500/20 bg-emerald-500/10 text-[10px] font-semibold text-emerald-300">
              {index + 1}
            </span>
            <span className="text-[12px] leading-relaxed text-slate-300">
              {step}
            </span>
          </li>
        ))}
      </ol>

      <p className="mt-4 text-[11px] leading-relaxed text-slate-500">
        After applying the fix, re-run ProofLoop and compare the before/after
        failure count. This is how ProofLoop proves the fix worked.
      </p>
    </section>
  );
}
