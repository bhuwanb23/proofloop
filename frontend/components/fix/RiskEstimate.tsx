import type { ExplorerRecommendation } from "@/components/explorer/types";
import { ClockIcon, ShieldIcon } from "@/components/dashboard/icons";

export function RiskEstimate({
  recommendation,
}: {
  recommendation: ExplorerRecommendation;
}) {
  const items = [
    {
      label: "Implementation Risk",
      value: recommendation.implementation_risk ?? "Low",
      icon: <ShieldIcon className="size-3.5" />,
    },
    {
      label: "Blast Radius",
      value: recommendation.blast_radius ?? "Limited",
      icon: <ShieldIcon className="size-3.5" />,
    },
    {
      label: "Estimated Effort",
      value: recommendation.estimated_effort ?? "15 minutes",
      icon: <ClockIcon className="size-3.5" />,
    },
  ];

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <h2 className="text-sm font-semibold text-white">Risk Estimate</h2>
      <div className="mt-3 grid gap-2">
        {items.map((item) => (
          <div
            key={item.label}
            className="flex items-center justify-between gap-3 rounded-xl border border-white/5 bg-slate-950/60 px-3 py-2"
          >
            <span className="flex items-center gap-2 text-[11px] text-slate-500">
              {item.icon}
              {item.label}
            </span>
            <span className="text-[11px] font-semibold text-slate-200">
              {item.value}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
