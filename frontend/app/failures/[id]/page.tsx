"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { DashboardHeader } from "@/components/dashboard/DashboardHeader";
import { EvidencePanel } from "@/components/explorer/EvidencePanel";
import { ExamplesPanel } from "@/components/explorer/ExamplesPanel";
import { ExplorerFixPanel } from "@/components/explorer/ExplorerFixPanel";
import { ExplorerHeader } from "@/components/explorer/ExplorerHeader";
import { ImpactPanel } from "@/components/explorer/ImpactPanel";
import { RootCauseSnapshot } from "@/components/explorer/RootCauseSnapshot";
import { TimelinePanel } from "@/components/explorer/TimelinePanel";
import type { ExplorerPayload } from "@/components/explorer/types";
import { AlertIcon } from "@/components/dashboard/icons";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function FailureExplorerPage() {
  const params = useParams<{ id: string }>();
  const clusterId = params?.id ? decodeURIComponent(params.id) : "";
  const [payload, setPayload] = useState<ExplorerPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      if (!clusterId) return;
      try {
        const baseline = await fetch("/demo/traces/policy_drift.json").then((r) =>
          r.json(),
        );
        const res = await fetch(`${API_BASE}/api/v1/failures/explorer`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            trace: baseline,
            affected_count: 386,
            cluster_id: clusterId,
          }),
          cache: "no-store",
        });
        if (!res.ok) throw new Error(`Explorer failed: ${res.status}`);
        const json = (await res.json()) as ExplorerPayload;
        if (!cancelled) setPayload(json);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load failure");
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

  if (!payload) {
    return (
      <main className="min-h-screen bg-slate-950 px-5 py-6 sm:px-8 sm:py-8">
        <div className="mx-auto max-w-6xl animate-pulse space-y-5">
          <div className="h-8 rounded-lg bg-white/5" />
          <div className="h-44 rounded-3xl bg-white/5" />
          <div className="h-28 rounded-3xl bg-white/5" />
          <div className="h-64 rounded-3xl bg-white/5" />
        </div>
      </main>
    );
  }

  const { cluster, evidence, root_cause, recommendation, examples, timeline } = payload;

  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(79,140,255,0.07),_transparent_55%)]" />
      <div className="relative mx-auto max-w-6xl space-y-5 px-5 py-6 sm:px-8 sm:py-8">
        <DashboardHeader live />

        <ExplorerHeader
          cluster={cluster}
          firstSeen={payload.first_seen}
          lastSeen={payload.last_seen}
          confidence={root_cause.confidence}
        />

        <div className="grid gap-5 lg:grid-cols-5">
          <div className="space-y-5 lg:col-span-3">
            <ImpactPanel cluster={cluster} />
            <RootCauseSnapshot rootCause={root_cause} />
            <EvidencePanel evidence={evidence} clusterId={cluster.cluster_id} />
            <ExamplesPanel examples={examples} />
          </div>

          <div className="space-y-5 lg:col-span-2">
            <TimelinePanel timeline={timeline} />
            <ExplorerFixPanel
              recommendation={recommendation}
              clusterId={cluster.cluster_id}
            />
            <div className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 text-[11px] leading-relaxed text-slate-500">
              Investigation starts with meaning: failure mode → root cause →
              evidence → representative examples. Raw spans and logs stay out of
              the primary workspace.
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}
