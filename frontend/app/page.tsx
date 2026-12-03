"use client";

import { useEffect, useMemo, useState } from "react";

import { ClusterList } from "@/components/dashboard/ClusterList";
import { DashboardHeader } from "@/components/dashboard/DashboardHeader";
import { FilterBar, type FilterState } from "@/components/dashboard/FilterBar";
import { FixCard } from "@/components/dashboard/FixCard";
import { HeroCard } from "@/components/dashboard/HeroCard";
import { ImprovementCard } from "@/components/dashboard/ImprovementCard";
import { MetricCard } from "@/components/dashboard/MetricCard";
import { RootCauseCard } from "@/components/dashboard/RootCauseCard";
import {
  AlertIcon,
  CheckIcon,
  LayersIcon,
  ShieldIcon,
  UsersIcon,
} from "@/components/dashboard/icons";
import type {
  Cluster,
  Recommendation,
  ReverifyReport,
  RootCause,
} from "@/components/dashboard/types";
import {
  DEMO_PRESETS,
  modeFromSearch,
  type DemoMode,
} from "@/lib/demo-modes";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

type DashboardData = {
  clusters: Cluster[];
  rootCauses: RootCause[];
  recommendations: Recommendation[];
  reports: ReverifyReport[];
};

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    cache: "no-store",
  });
  if (!res.ok) throw new Error(`${path} failed: ${res.status}`);
  return (await res.json()) as T;
}

export default function DashboardPage() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<FilterState>({
    search: "",
    severity: "all",
    connector: "all",
  });
  const [mode] = useState<DemoMode>(() =>
    typeof window === "undefined" ? "drift" : modeFromSearch(window.location.search),
  );
  const preset = DEMO_PRESETS[mode];

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const [baseline, after] = await Promise.all([
          fetch(preset.trace).then((r) => r.json()),
          fetch(preset.afterTrace).then((r) => r.json()),
        ]);

        if (mode === "healthy") {
          const clusterRes = await post<{ clusters: Cluster[] }>(
            "/api/v1/failures/cluster",
            { trace: baseline, affected_count: 0 },
          );
          if (cancelled) return;
          setData({
            clusters: clusterRes.clusters ?? [],
            rootCauses: [],
            recommendations: [],
            reports: [],
          });
          return;
        }

        const affected = preset.affectedCount;
        const [clusterRes, rootRes, fixRes, revRes] = await Promise.all([
          post<{ clusters: Cluster[] }>("/api/v1/failures/cluster", {
            trace: baseline,
            affected_count: affected,
          }),
          post<{ root_causes: RootCause[] }>("/api/v1/failures/root-cause", {
            trace: baseline,
            affected_count: affected,
          }),
          post<{ recommendations: Recommendation[] }>(
            "/api/v1/failures/fix-recommendation",
            { trace: baseline, affected_count: affected },
          ),
          post<{ reports: ReverifyReport[] }>("/api/v1/reverification/compare", {
            baseline_trace: baseline,
            after_trace: after,
            before_affected_count: 386,
            after_affected_count: 16,
          }),
        ]);

        if (cancelled) return;
        setData({
          clusters: clusterRes.clusters ?? [],
          rootCauses: rootRes.root_causes ?? [],
          recommendations: fixRes.recommendations ?? [],
          reports: revRes.reports ?? [],
        });
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load dashboard");
        }
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [mode, preset.affectedCount, preset.afterTrace, preset.trace]);

  const metrics = useMemo(() => {
    const clusters = data?.clusters ?? [];
    const top = clusters[0];
    const critical = clusters.filter((c) => c.severity === "Critical").length;
    const affected = top?.affected_entities
      ? top.affected_entities
      : clusters.reduce((sum, c) => sum + (c.affected_entities ?? 0), 0);
    const confidence =
      data?.rootCauses[0]?.confidence ?? (mode === "healthy" ? 1 : 0.98);
    return { top, critical, affected, confidence };
  }, [data, mode]);

  if (error) {
    return (
      <main className="grid min-h-screen place-items-center bg-slate-950 px-6">
        <div className="max-w-md rounded-2xl border border-red-500/20 bg-red-500/5 p-6 text-center">
          <AlertIcon className="mx-auto size-8 text-red-400" />
          <p className="mt-3 text-sm text-red-300">{error}</p>
          <p className="mt-2 text-xs text-slate-500">
            Start the ProofLoop API and refresh.
          </p>
        </div>
      </main>
    );
  }

  if (!data) {
    return (
      <main className="min-h-screen bg-slate-950 px-6 py-8">
        <div className="mx-auto max-w-6xl animate-pulse space-y-6">
          <div className="h-10 rounded-xl bg-white/5" />
          <div className="h-56 rounded-3xl bg-white/5" />
          <div className="grid grid-cols-2 gap-4 md:grid-cols-4">
            {Array.from({ length: 4 }).map((_, i) => (
              <div key={i} className="h-24 rounded-2xl bg-white/5" />
            ))}
          </div>
          <div className="h-64 rounded-3xl bg-white/5" />
        </div>
      </main>
    );
  }

  const { clusters, rootCauses, recommendations, reports } = data;
  const connectors = Array.from(
    new Set(
      clusters
        .map((c) => c.failure_type)
        .filter((value): value is string => Boolean(value)),
    ),
  );
  const visibleClusters = clusters.filter((c) => {
    const matchesSearch = filters.search
      ? `${c.name} ${c.root_cause} ${c.failure_type}`
          .toLowerCase()
          .includes(filters.search.toLowerCase())
      : true;
    const matchesSeverity =
      filters.severity === "all" || c.severity === filters.severity;
    const matchesConnector =
      filters.connector === "all" || c.failure_type === filters.connector;
    return matchesSearch && matchesSeverity && matchesConnector;
  });
  const top = metrics.top;
  const rootCause = rootCauses[0];
  const recommendation = recommendations[0];
  const report =
    reports.find((r) => r.cluster === top?.name) ?? reports[0];

  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(79,140,255,0.08),_transparent_55%)]" />
      <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-blue-400/25 to-transparent" />

      <div className="relative mx-auto max-w-6xl space-y-5 px-5 py-6 sm:px-8 sm:py-8">
        <DashboardHeader live />

        <HeroCard
          cluster={top}
          rootCause={rootCause}
          affected={metrics.affected}
        />

        <section className="grid grid-cols-2 gap-3 md:grid-cols-4">
          <MetricCard
            label="Affected Customers"
            value={metrics.affected.toLocaleString()}
            hint="Downstream users exposed"
            icon={<UsersIcon className="size-4" />}
            accent="text-white"
          />
          <MetricCard
            label="Critical Clusters"
            value={metrics.critical}
            hint="Failure modes at highest risk"
            icon={<LayersIcon className="size-4" />}
            accent={metrics.critical > 0 ? "text-red-300" : "text-emerald-300"}
          />
          <MetricCard
            label="Verification Coverage"
            value="97%"
            hint="Reality coverage across claims"
            icon={<ShieldIcon className="size-4" />}
            accent="text-blue-300"
          />
          <MetricCard
            label="Detection Confidence"
            value={`${Math.round(metrics.confidence * 100)}%`}
            hint="Evidence support for findings"
            icon={<CheckIcon className="size-4" />}
            accent="text-emerald-300"
          />
        </section>

        <div className="grid gap-5 lg:grid-cols-5">
          <div className="space-y-5 lg:col-span-3">
            <FilterBar
              value={filters}
              onChange={setFilters}
              connectors={connectors}
            />
            <ClusterList clusters={visibleClusters} />
            {preset.showImprovement && (
              <ImprovementCard
                report={report}
                href={`/before-after/${encodeURIComponent(top?.cluster_id ?? "")}`}
              />
            )}
          </div>

          <div className="space-y-5 lg:col-span-2">
            <RootCauseCard rootCause={rootCause} />
            <FixCard recommendation={recommendation} />
          </div>
        </div>

        <footer className="flex flex-col items-start justify-between gap-2 border-t border-white/5 pt-4 text-[11px] text-slate-600 sm:flex-row sm:items-center">
          <span>ProofLoop — Reality Verification Layer for AI systems</span>
          <span>Claims verified against Stripe, Git, and policy artifacts</span>
        </footer>
      </div>
    </main>
  );
}
