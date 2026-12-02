import type { ExplorerRecommendation } from "@/components/explorer/types";
import { AlertIcon } from "@/components/dashboard/icons";

export function PatchPreviewCard({
  recommendation,
}: {
  recommendation: ExplorerRecommendation;
}) {
  const lines = recommendation.patch_preview.split("\n");

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex flex-wrap items-center gap-2">
        <h2 className="text-sm font-semibold text-white">Patch Preview</h2>
        <span className="ml-auto rounded-full border border-amber-500/20 bg-amber-500/10 px-2.5 py-1 text-[10px] font-medium text-amber-300">
          {recommendation.patch_label ||
            "Suggested Patch (Not Verified) - Review Before Applying"}
        </span>
      </div>

      <div className="mt-4 overflow-hidden rounded-2xl border border-white/5 bg-slate-950">
        {lines.map((line, index) => {
          const removed = line.startsWith("-");
          const added = line.startsWith("+");
          return (
            <div
              key={`${index}-${line}`}
              className={`flex gap-3 border-b border-white/[0.03] px-3 py-2 font-mono text-[11px] last:border-0 ${
                removed
                  ? "bg-red-500/[0.07] text-red-300"
                  : added
                  ? "bg-emerald-500/[0.07] text-emerald-300"
                  : "text-slate-400"
              }`}
            >
              <span className="w-4 shrink-0 text-slate-600">
                {removed || added ? line[0] : " "}
              </span>
              <span className="whitespace-pre-wrap">
                {removed || added ? line.slice(1) : line}
              </span>
            </div>
          );
        })}
      </div>

      <div className="mt-3 flex items-start gap-2 text-[11px] text-slate-500">
        <AlertIcon className="mt-0.5 size-3.5 shrink-0 text-amber-400" />
        ProofLoop never applies this patch automatically. Review and apply it in
        your editor before reverifying.
      </div>
    </section>
  );
}
