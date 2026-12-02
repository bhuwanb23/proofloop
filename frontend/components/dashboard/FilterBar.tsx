"use client";

import { SearchIcon } from "@/components/dashboard/icons";

export type FilterState = {
  search: string;
  severity: string;
  connector: string;
};

export function FilterBar({
  value,
  onChange,
  connectors,
}: {
  value: FilterState;
  onChange: (next: FilterState) => void;
  connectors: string[];
}) {
  return (
    <div className="flex flex-col gap-2 rounded-2xl border border-white/5 bg-white/[0.02] p-3 sm:flex-row sm:items-center">
      <label className="flex flex-1 items-center gap-2 rounded-xl border border-white/5 bg-slate-950 px-3 py-2 text-xs text-slate-400 focus-within:border-white/15">
        <SearchIcon className="size-3.5" />
        <input
          value={value.search}
          onChange={(e) => onChange({ ...value, search: e.target.value })}
          placeholder="Search failures, connectors, files…"
          className="w-full bg-transparent text-slate-200 outline-none placeholder:text-slate-600"
        />
      </label>

      <select
        value={value.severity}
        onChange={(e) => onChange({ ...value, severity: e.target.value })}
        className="rounded-xl border border-white/5 bg-slate-950 px-3 py-2 text-xs text-slate-300 outline-none"
      >
        <option value="all">All severity</option>
        <option value="Critical">Critical</option>
        <option value="High">High</option>
        <option value="Medium">Medium</option>
        <option value="Low">Low</option>
      </select>

      <select
        value={value.connector}
        onChange={(e) => onChange({ ...value, connector: e.target.value })}
        className="rounded-xl border border-white/5 bg-slate-950 px-3 py-2 text-xs text-slate-300 outline-none"
      >
        <option value="all">All connectors</option>
        {connectors.map((connector) => (
          <option key={connector} value={connector}>
            {connector}
          </option>
        ))}
      </select>
    </div>
  );
}
