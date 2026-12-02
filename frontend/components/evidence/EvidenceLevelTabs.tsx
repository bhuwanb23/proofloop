export type EvidenceLevel = "executive" | "engineer" | "raw";

const LEVELS: Array<{ id: EvidenceLevel; label: string; hint: string }> = [
  { id: "executive", label: "Executive", hint: "The short version" },
  { id: "engineer", label: "Engineer", hint: "Claim, artifact, diff" },
  { id: "raw", label: "Raw", hint: "Auditable JSON" },
];

export function EvidenceLevelTabs({
  value,
  onChange,
}: {
  value: EvidenceLevel;
  onChange: (level: EvidenceLevel) => void;
}) {
  return (
    <div className="flex flex-wrap items-center gap-1 rounded-2xl border border-white/5 bg-white/[0.02] p-1">
      {LEVELS.map((level) => {
        const active = level.id === value;
        return (
          <button
            key={level.id}
            type="button"
            onClick={() => onChange(level.id)}
            className={`flex-1 rounded-xl px-3 py-2 text-left transition ${
              active
                ? "bg-white/[0.07] text-white"
                : "text-slate-500 hover:bg-white/[0.03] hover:text-slate-300"
            }`}
          >
            <div className="text-xs font-medium">{level.label}</div>
            <div className="text-[10px] text-slate-500">{level.hint}</div>
          </button>
        );
      })}
    </div>
  );
}
