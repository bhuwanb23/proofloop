import type { ExplorerExample } from "@/components/explorer/types";
import { AlertIcon, CheckIcon } from "@/components/dashboard/icons";

export function ExamplesPanel({ examples }: { examples: ExplorerExample[] }) {
  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <AlertIcon className="size-4 text-slate-400" />
        <h2 className="text-sm font-semibold text-white">Representative Examples</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-slate-500">
          Showing {Math.min(examples.length, 5)} of many
        </span>
      </div>

      <div className="mt-4 space-y-2">
        {examples.length === 0 && (
          <div className="rounded-2xl border border-white/5 bg-slate-950/60 p-4 text-sm text-slate-400">
            No representative examples captured for this cluster.
          </div>
        )}
        {examples.map((example, index) => (
          <div
            key={example.failure_id}
            className="rounded-2xl border border-white/5 bg-slate-950/60 p-4"
          >
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-2 text-xs font-medium text-slate-200">
                <span className="grid size-6 place-items-center rounded-lg border border-white/5 bg-white/[0.03] text-[10px] text-slate-400">
                  {index + 1}
                </span>
                {example.claim_type || "verification"}
              </div>
              <span className="rounded-full border border-white/5 bg-white/[0.03] px-2 py-0.5 text-[10px] uppercase tracking-wide text-slate-400">
                {example.source}
              </span>
            </div>
            <p className="mt-3 text-sm text-slate-300">{example.claim_text || example.summary}</p>
            <div className="mt-3 flex flex-wrap gap-2 text-[10px] text-slate-500">
              <span className="inline-flex items-center gap-1">
                <CheckIcon className="size-3 text-red-400" />
                {example.summary}
              </span>
              <span>·</span>
              <span>{Math.round(example.confidence * 100)}% matched</span>
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
