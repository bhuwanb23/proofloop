import Link from "next/link";

import type { Cluster, RootCause } from "@/components/dashboard/types";
import { severityTone } from "@/components/dashboard/types";
import { AlertIcon, ClockIcon } from "@/components/dashboard/icons";

function ConfidenceRing({
  value,
  color,
}: {
  value: number;
  color: string;
}) {
  const radius = 34;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference * (1 - value);

  return (
    <div className="relative grid size-28 place-items-center">
      <svg className="size-28 -rotate-90" viewBox="0 0 80 80">
        <circle
          cx="40"
          cy="40"
          r={radius}
          fill="none"
          stroke="rgba(255,255,255,0.08)"
          strokeWidth="6"
        />
        <circle
          cx="40"
          cy="40"
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth="6"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
        />
      </svg>
      <div className="absolute text-center">
        <div className="text-xl font-semibold text-white">
          {Math.round(value * 100)}%
        </div>
        <div className="text-[10px] uppercase tracking-widest text-slate-400">
          Confidence
        </div>
      </div>
    </div>
  );
}

export function HeroCard({
  cluster,
  rootCause,
  affected,
}: {
  cluster?: Cluster;
  rootCause?: RootCause;
  affected: number;
}) {
  const tone = severityTone(cluster?.severity);
  const confidence = rootCause?.confidence ?? (cluster ? 0.98 : 1);

  return (
    <section
      className={`relative overflow-hidden rounded-3xl border border-red-500/20 bg-gradient-to-br from-red-950/70 via-slate-950 to-slate-950 p-6 sm:p-8 ${tone.glow}`}
    >
      <div className="pointer-events-none absolute -right-24 -top-24 size-64 rounded-full bg-red-500/10 blur-3xl" />
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-red-400/40 to-transparent" />

      <div className="relative flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
        <div className="space-y-4">
          <div
            className={`flex items-center gap-2 text-[11px] font-semibold uppercase tracking-[0.2em] ${
              cluster ? "text-red-300" : "text-emerald-300"
            }`}
          >
            <AlertIcon className="size-4" />
            {cluster ? `${cluster.severity} failure detected` : "No failure detected"}
          </div>

          <div>
            <h1 className="text-4xl font-semibold tracking-tight text-white sm:text-5xl">
              {cluster?.name ?? "No Critical Failures"}
            </h1>
            <p className="mt-2 text-lg text-slate-300">
              <span className={`font-semibold ${tone.text}`}>
                {affected} Customers Affected
              </span>
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3 text-xs">
            <span className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-slate-300">
              <span className={`size-1.5 rounded-full ${tone.dot}`} />
              Risk: {cluster?.severity ?? "None"}
            </span>
            <span className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-white/[0.04] px-3 py-1.5 text-slate-400">
              <ClockIcon className="size-3.5" />
              Detected just now
            </span>
            {cluster && (
              <Link
                href={`/failures/${encodeURIComponent(cluster.cluster_id)}`}
                className="inline-flex items-center gap-1.5 rounded-full border border-red-400/20 bg-red-500/10 px-3 py-1.5 font-medium text-red-200 transition hover:border-red-400/40 hover:bg-red-500/20"
              >
                Investigate
                <span aria-hidden>→</span>
              </Link>
            )}
          </div>
        </div>

        <ConfidenceRing value={confidence} color={tone.ring} />
      </div>
    </section>
  );
}
