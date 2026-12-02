import type {
  ExplorerCluster,
  ExplorerRecommendation,
  ExplorerRootCause,
} from "@/components/explorer/types";
import { CheckIcon, WrenchIcon } from "@/components/dashboard/icons";

export function FixHero({
  recommendation,
  rootCause,
  cluster,
}: {
  recommendation: ExplorerRecommendation;
  rootCause: ExplorerRootCause;
  cluster: ExplorerCluster;
}) {
  const priority =
    recommendation.priority === "HIGH"
      ? "Fix Immediately"
      : recommendation.priority === "MEDIUM"
      ? "Fix This Sprint"
      : "Monitor";

  const rows = [
    {
      label: "Action",
      value: recommendation.title,
    },
    {
      label: "Why",
      value: rootCause.description,
    },
    {
      label: "Expected result",
      value: `Potentially reduces ${cluster.affected_entities.toLocaleString()} failures and removes ${cluster.name}.`,
    },
  ];

  return (
    <section className="relative overflow-hidden rounded-3xl border border-blue-500/20 bg-gradient-to-br from-blue-950/60 via-slate-950 to-slate-950 p-6 shadow-[0_0_80px_-30px_rgba(59,130,246,0.4)] sm:p-8">
      <div className="pointer-events-none absolute -right-24 -top-24 size-64 rounded-full bg-blue-500/10 blur-3xl" />
      <div className="relative flex flex-wrap items-center gap-2">
        <div className="flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.2em] text-blue-300">
          <WrenchIcon className="size-4" />
          Recommended Fix
        </div>
        <span className="ml-auto rounded-full border border-blue-400/30 bg-blue-500/15 px-3 py-1 text-[10px] font-semibold uppercase tracking-wide text-blue-200">
          {priority}
        </span>
      </div>

      <div className="relative mt-5 grid gap-3 lg:grid-cols-3">
        {rows.map((row) => (
          <div
            key={row.label}
            className="rounded-2xl border border-white/5 bg-slate-950/50 p-4"
          >
            <div className="text-[10px] uppercase tracking-[0.16em] text-slate-500">
              {row.label}
            </div>
            <p className="mt-2 text-[13px] leading-relaxed text-slate-200">
              {row.value}
            </p>
          </div>
        ))}
      </div>

      <div className="relative mt-4 flex flex-wrap items-center gap-2">
        <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-2.5 py-1 text-[10px] text-emerald-300">
          <CheckIcon className="size-3" />
          Evidence-backed
        </span>
        <span className="rounded-full border border-white/5 bg-white/[0.03] px-2.5 py-1 text-[10px] text-slate-400">
          {recommendation.priority} priority
        </span>
      </div>
    </section>
  );
}
