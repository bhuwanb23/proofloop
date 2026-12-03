"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { DashboardHeader } from "@/components/dashboard/DashboardHeader";
import { AlertIcon, ArrowRightIcon } from "@/components/dashboard/icons";
import { BeforeAfterHero } from "@/components/before-after/BeforeAfterHero";
import { ClusterChanges } from "@/components/before-after/ClusterChanges";
import { ExecutiveSummary } from "@/components/before-after/ExecutiveSummary";
import { ImpactReduction } from "@/components/before-after/ImpactReduction";
import { RootCauseStatus } from "@/components/before-after/RootCauseStatus";
import { VerificationSuccess } from "@/components/before-after/VerificationSuccess";
import type { ReverifyReport } from "@/components/dashboard/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function BeforeAfterPage() {
  const params = useParams<{ id: string }>();
  const clusterId = params?.id ? decodeURIComponent(params.id) : "";
  const [report, setReport] = useState<ReverifyReport | null>(null);
  const [clusterName, setClusterName] = useState<string | null>(null);
  const [clusterIdUsed, setClusterIdUsed] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      if (!clusterId) return;
      try {
        const baseline = await fetch("/demo/traces/policy_drift.json").then((r) =>
          r.json(),
        );
        const after = await fetch("/demo/traces/policy_drift_after.json").then((r) =>
          r.json(),
        );
        const clusterRes = await fetch(`${API_BASE}/api/v1/failures/cluster`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ trace: baseline, affected_count: 386 }),
          cache: "no-store",
        });
        if (!clusterRes.ok) throw new Error("Failed to load cluster for before/after");
        const clusterJson = (await clusterRes.json()) as {
          clusters?: Array<{ cluster_id: string; name: string }>;
        };
        const matched = (clusterJson.clusters ?? []).find(
          (c) => c.cluster_id === clusterId,
        );
        if (!matched) throw new Error("Cluster not found for before/after");

        const revRes = await fetch(`${API_BASE}/api/v1/reverification/compare`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            baseline_trace: baseline,
            after_trace: after,
            before_affected_count: 386,
            after_affected_count: 16,
          }),
          cache: "no-store",
        });
        if (!revRes.ok) throw new Error("Failed to load before/after reverification");
        const revJson = (await revRes.json()) as { reports?: ReverifyReport[] };
        const selected = (revJson.reports ?? []).find(
          (r) => r.cluster === matched.name,
        );
        if (!selected) throw new Error("Before/after report not found");

        if (!cancelled) {
          setReport(selected);
          setClusterName(matched.name);
          setClusterIdUsed(matched.cluster_id);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load before/after");
        }
      }
    }

    load();
    return () => {
      cancelled = true;
    };
  }, [clusterId]);

  if (error) {
    return (
      <main className="grid min-h-screen place-items-center bg-slate-950 px-6">
        <div className="max-w-md rounded-2xl border border-red-500/20 bg-red-500/5 p-6 text-center">
          <AlertIcon className="mx-auto size-8 text-red-400" />
          <p className="mt-3 text-sm text-red-300">{error}</p>
        </div>
      </main>
    );
  }

  if (!report || !clusterName) {
    return (
      <main className="min-h-screen bg-slate-950 px-5 py-6 sm:px-8 sm:py-8">
        <div className="mx-auto max-w-6xl animate-pulse space-y-5">
          <div className="h-8 rounded-lg bg-white/5" />
          <div className="h-72 rounded-3xl bg-white/5" />
          <div className="grid gap-5 md:grid-cols-2">
            <div className="h-52 rounded-3xl bg-white/5" />
            <div className="h-52 rounded-3xl bg-white/5" />
          </div>
        </div>
      </main>
    );
  }

  const before = report.before_count;
  const after = report.after_count;
  const prevented = before - after;
  const improvement = report.improvement_percent;
  const severityBefore = report.severity_before;
  const severityAfter = report.severity_after;

  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(16,185,129,0.07),_transparent_55%)]" />
      <div className="relative mx-auto max-w-6xl space-y-5 px-5 py-6 sm:px-8 sm:py-8">
        <DashboardHeader live />

        <BeforeAfterHero
          clusterName={`${clusterName} Reduced`}
          before={before}
          after={after}
          improvement={improvement}
          prevented={prevented}
          status={report.status}
        />

        <section className="rounded-3xl border border-emerald-500/15 bg-emerald-500/[0.03] p-5 sm:p-6">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-1 text-[10px] font-semibold text-emerald-300">
              ✅ Fix verified
            </span>
            <span className="text-[11px] uppercase tracking-wide text-emerald-400/80">
              The final ProofLoop proof point
            </span>
            <a
              href={`/fixes/${encodeURIComponent(clusterIdUsed ?? clusterId)}`}
              className="ml-auto inline-flex items-center gap-1.5 rounded-full bg-blue-500 px-3 py-1.5 text-[11px] font-semibold text-white transition hover:bg-blue-400"
            >
              Back to fix panel
              <ArrowRightIcon className="size-3" />
            </a>
          </div>
        </section>

        <div className="grid gap-5 lg:grid-cols-5">
          <div className="space-y-5 lg:col-span-3">
            <ImpactReduction
              before={report.blast_radius_before}
              after={report.blast_radius_after}
              prevented={prevented}
            />
            <RootCauseStatus status={report.status} name={clusterName} />
          </div>

          <div className="space-y-5 lg:col-span-2">
            <ClusterChanges
              before={severityBefore}
              after={severityAfter}
              name={clusterName}
            />
            <VerificationSuccess
              beforePassRate={0.32}
              afterPassRate={0.96}
              status={report.status}
            />
          </div>
        </div>

        <ExecutiveSummary
          clusterName={clusterName}
          before={before}
          after={after}
          prevented={prevented}
          improvement={improvement}
          severityBefore={severityBefore}
          severityAfter={severityAfter}
          summary={report.executive_summary}
        />

        <div className="flex flex-wrap items-center gap-2">
          <a
            href={`/failures/${encodeURIComponent(clusterIdUsed ?? clusterId)}`}
            className="inline-flex items-center gap-2 rounded-xl border border-white/10 px-3 py-2 text-xs font-medium text-slate-300 transition hover:bg-white/5"
          >
            View evidence
            <ArrowRightIcon className="size-3.5" />
          </a>
          <a
            href={`/fixes/${encodeURIComponent(clusterIdUsed ?? clusterId)}`}
            className="inline-flex items-center gap-2 rounded-xl border border-white/10 px-3 py-2 text-xs font-medium text-slate-300 transition hover:bg-white/5"
          >
            View fix panel
            <ArrowRightIcon className="size-3.5" />
          </a>
        </div>
      </div>
    </main>
  );
}
