import { SearchIcon, ShieldIcon } from "@/components/dashboard/icons";

export function DashboardHeader({ live }: { live: boolean }) {
  return (
    <header className="flex items-center justify-between gap-4">
      <div className="flex items-center gap-3">
        <div className="grid size-10 place-items-center rounded-xl bg-gradient-to-br from-blue-500 to-indigo-600 text-white shadow-lg shadow-blue-500/20">
          <ShieldIcon className="size-5" />
        </div>
        <div>
          <div className="text-sm font-semibold tracking-tight text-white">
            ProofLoop
          </div>
          <div className="text-[11px] text-slate-500">
            Reality Verification Layer
          </div>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <button
          type="button"
          className="hidden items-center gap-2 rounded-full border border-white/5 bg-white/[0.03] px-3 py-2 text-xs text-slate-400 transition hover:border-white/10 hover:text-slate-200 sm:flex"
        >
          <SearchIcon className="size-3.5" />
          Search findings
        </button>
        <span className="flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-2 text-[11px] font-medium text-emerald-300">
          <span className="relative flex size-1.5">
            {live && (
              <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-400 opacity-75" />
            )}
            <span className="relative inline-flex size-1.5 rounded-full bg-emerald-400" />
          </span>
          Live
        </span>
      </div>
    </header>
  );
}
