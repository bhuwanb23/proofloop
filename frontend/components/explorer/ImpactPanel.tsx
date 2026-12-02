import type { ExplorerCluster } from "@/components/explorer/types";
import { ShieldIcon } from "@/components/dashboard/icons";

export function ImpactPanel({ cluster }: { cluster: ExplorerCluster }) {
  const high = cluster.severity === "Critical" || cluster.severity === "High";
  const items = [
    { label: "Customer Impact", value: high ? "High" : "Medium" },
    { label: "Financial Risk", value: cluster.source === "stripe" ? "High" : "Medium" },
    { label: "Trust Risk", value: "High" },
    { label: "Engineering Risk", value: "Low" },
  ];

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <ShieldIcon className="size-4 text-blue-300" />
        <h2 className="text-sm font-semibold text-white">Impact Summary</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-slate-500">
          Severity score {cluster.severity_score}
        </span>
      </div>
      <div className="mt-4 grid grid-cols-2 gap-2 sm:grid-cols-4">
        {items.map((item) => (
          <div key={item.label} className="rounded-2xl border border-white/5 bg-slate-950/60 p-3">
            <div className="text-[10px] uppercase tracking-wide text-slate-500">
              {item.label}
            </div>
            <div className="mt-1 text-sm font-semibold text-slate-200">
              {item.value}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
