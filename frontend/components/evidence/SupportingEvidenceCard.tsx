import type { ExplorerEvidence } from "@/components/explorer/types";
import { formatValue } from "@/components/evidence/format";
import { LayersIcon } from "@/components/dashboard/icons";

type Row = {
  label: string;
  primary: string;
  facts: Array<{ key: string; value: unknown }>;
};

function normalise(item: Record<string, unknown>): Row {
  const facts = (item.facts ?? {}) as Record<string, unknown>;
  const primary =
    item.reason ??
    item.value ??
    item.detail ??
    item.band ??
    item.score ??
    item.description ??
    "Captured";
  return {
    label: String(item.label ?? item.kind ?? "Evidence"),
    primary: String(primary),
    facts: Object.entries(facts)
      .slice(0, 4)
      .map(([key, value]) => ({ key, value })),
  };
}

export function SupportingEvidenceCard({ evidence }: { evidence: ExplorerEvidence }) {
  const details = evidence.artifact.details ?? {};
  const artifactFacts = ["policy_version", "effective_date", "active_version", "claimed_version"]
    .filter((key) => key in details)
    .map((key) => ({ label: key.replaceAll("_", " "), value: details[key] }));

  const rows = (evidence.evidence ?? []).slice(0, 6).map(normalise);

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <LayersIcon className="size-4 text-slate-400" />
        <h2 className="text-sm font-semibold text-white">Supporting Evidence</h2>
        <span className="ml-auto text-[10px] uppercase tracking-wide text-slate-500">
          Independently verifiable
        </span>
      </div>

      <div className="mt-4 grid gap-2 sm:grid-cols-2">
        {artifactFacts.map((fact) => (
          <div
            key={fact.label}
            className="rounded-2xl border border-white/5 bg-slate-950/60 p-3"
          >
            <div className="text-[10px] uppercase tracking-wide text-slate-500">
              {fact.label}
            </div>
            <div className="mt-1 truncate font-mono text-xs text-slate-200">
              {formatValue(fact.value)}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-2 space-y-2">
        {rows.map((row, index) => (
          <div
            key={`${row.label}-${index}`}
            className="rounded-2xl border border-white/5 bg-slate-950/60 p-3"
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-[10px] uppercase tracking-[0.16em] text-slate-500">
                {row.label}
              </span>
              <span className="text-[10px] text-slate-600">evidence {index + 1}</span>
            </div>
            <div className="mt-1 truncate text-xs text-slate-300">{row.primary}</div>
            {row.facts.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1.5">
                {row.facts.map((fact) => (
                  <span
                    key={fact.key}
                    className="rounded-md border border-white/5 bg-white/[0.03] px-2 py-1 font-mono text-[10px] text-slate-400"
                  >
                    {fact.key}={formatValue(fact.value)}
                  </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}
