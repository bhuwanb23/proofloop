"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { DashboardHeader } from "@/components/dashboard/DashboardHeader";
import { AlertIcon, ArrowRightIcon } from "@/components/dashboard/icons";
import { AlternativeFixes } from "@/components/fix/AlternativeFixes";
import { FixHero } from "@/components/fix/FixHero";
import { FixProblemSummary } from "@/components/fix/FixProblemSummary";
import { FixRootCause } from "@/components/fix/FixRootCause";
import { LocationList } from "@/components/fix/LocationList";
import { PatchPreviewCard } from "@/components/fix/PatchPreviewCard";
import { PromptCard } from "@/components/fix/PromptCard";
import { RiskEstimate } from "@/components/fix/RiskEstimate";
import { VerificationPlanCard } from "@/components/fix/VerificationPlanCard";
import type { ExplorerPayload } from "@/components/explorer/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function FixPanelPage() {
  const params = useParams<{ id: string }>();
  const clusterId = params?.id ? decodeURIComponent(params.id) : "";
  const [payload, setPayload] = useState<ExplorerPayload | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      if (!clusterId) return;
      try {
        const trace = await fetch("/demo/traces/policy_drift.json").then((r) =>
          r.json(),
        );
        const res = await fetch(`${API_BASE}/api/v1/failures/explorer`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            trace,
            affected_count: 386,
            cluster_id: clusterId,
          }),
          cache: "no-store",
        });
        if (!res.ok) throw new Error(`Fix panel failed: ${res.status}`);
        const json = (await res.json()) as ExplorerPayload;
        if (!cancelled) setPayload(json);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load fix");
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
          <div className="h-40 rounded-3xl bg-white/5" />
          <div className="h-52 rounded-3xl bg-white/5" />
          <div className="h-64 rounded-3xl bg-white/5" />
        </div>
      </main>
    );
  }

  const { cluster, root_cause, recommendation } = payload;

  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(59,130,246,0.08),_transparent_55%)]" />
      <div className="relative mx-auto max-w-6xl space-y-5 px-5 py-6 sm:px-8 sm:py-8">
        <DashboardHeader live />

        <FixProblemSummary cluster={cluster} rootCause={root_cause} />
        <FixHero
          recommendation={recommendation}
          rootCause={root_cause}
          cluster={cluster}
        />

        <div className="grid gap-5 lg:grid-cols-5">
          <div className="space-y-5 lg:col-span-3">
            <FixRootCause rootCause={root_cause} />
            <LocationList recommendation={recommendation} />
            <PromptCard recommendation={recommendation} />
          </div>

          <div className="space-y-5 lg:col-span-2">
            <PatchPreviewCard recommendation={recommendation} />
            <VerificationPlanCard recommendation={recommendation} />
            <RiskEstimate recommendation={recommendation} />
            <AlternativeFixes recommendation={recommendation} />
          </div>
        </div>

        <footer className="flex flex-col items-start justify-between gap-2 border-t border-white/5 pt-4 text-[11px] text-slate-600 sm:flex-row sm:items-center">
          <span>ProofLoop recommends. You review and apply.</span>
          <Link
            href={`/before-after/${encodeURIComponent(clusterId)}`}
            className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-slate-950 shadow-lg shadow-emerald-500/20 transition hover:bg-emerald-400"
          >
            Continue to before/after
            <ArrowRightIcon className="size-3.5" />
          </Link>
        </footer>
      </div>
    </main>
  );
}
