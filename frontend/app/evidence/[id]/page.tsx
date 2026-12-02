"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import { DashboardHeader } from "@/components/dashboard/DashboardHeader";
import { AlertIcon, CheckIcon, ShieldIcon } from "@/components/dashboard/icons";
import { ArtifactCard } from "@/components/evidence/ArtifactCard";
import { ClaimCard } from "@/components/evidence/ClaimCard";
import { ConfidenceCard } from "@/components/evidence/ConfidenceCard";
import { DiffCard } from "@/components/evidence/DiffCard";
import {
  EvidenceLevelTabs,
  type EvidenceLevel,
} from "@/components/evidence/EvidenceLevelTabs";
import { EvidenceViewerHeader } from "@/components/evidence/EvidenceViewerHeader";
import { SupportingEvidenceCard } from "@/components/evidence/SupportingEvidenceCard";
import { formatValue } from "@/components/evidence/format";
import type { ExplorerPayload } from "@/components/explorer/types";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function EvidenceViewerPage() {
  const params = useParams<{ id: string }>();
  const clusterId = params?.id ? decodeURIComponent(params.id) : "";
  const [payload, setPayload] = useState<ExplorerPayload | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [level, setLevel] = useState<EvidenceLevel>("engineer");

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
        if (!res.ok) throw new Error(`Evidence failed: ${res.status}`);
        const json = (await res.json()) as ExplorerPayload;
        if (!cancelled) setPayload(json);
      } catch (err) {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : "Failed to load evidence");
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
        <div className="mx-auto max-w-5xl animate-pulse space-y-5">
          <div className="h-8 rounded-lg bg-white/5" />
          <div className="h-44 rounded-3xl bg-white/5" />
          <div className="h-10 rounded-2xl bg-white/5" />
          <div className="h-64 rounded-3xl bg-white/5" />
        </div>
      </main>
    );
  }

  const { cluster, evidence, examples } = payload;
  const example = examples[0];

  return (
    <main className="relative min-h-screen overflow-hidden bg-slate-950 text-slate-100">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,_rgba(16,185,129,0.06),_transparent_55%)]" />
      <div className="relative mx-auto max-w-5xl space-y-5 px-5 py-6 sm:px-8 sm:py-8">
        <DashboardHeader live />

        <EvidenceViewerHeader
          cluster={cluster}
          evidence={evidence}
          failureId={example?.failure_id ?? evidence.evidence_id}
        />

        <EvidenceLevelTabs value={level} onChange={setLevel} />

        {level === "executive" && (
          <ExecutiveEvidence payload={payload} />
        )}

        {level === "engineer" && (
          <div className="grid gap-5 lg:grid-cols-5">
            <div className="space-y-5 lg:col-span-3">
              <ClaimCard
                evidence={evidence}
                example={example}
                timestamp="2026-11-28 14:31"
              />
              <ArtifactCard evidence={evidence} />
              <DiffCard evidence={evidence} />
            </div>
            <div className="space-y-5 lg:col-span-2">
              <ConfidenceCard evidence={evidence} />
              <SupportingEvidenceCard evidence={evidence} />
            </div>
          </div>
        )}

        {level === "raw" && (
          <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5">
            <div className="flex items-center justify-between">
              <h2 className="text-sm font-semibold text-white">Raw Proof</h2>
              <span className="text-[10px] uppercase tracking-wide text-slate-500">
                Auditable JSON
              </span>
            </div>
            <pre className="mt-3 max-h-[70vh] overflow-auto rounded-2xl border border-white/5 bg-slate-950 p-4 text-[11px] leading-relaxed text-slate-400">
              {JSON.stringify(payload, null, 2)}
            </pre>
          </section>
        )}
      </div>
    </main>
  );
}

function ExecutiveEvidence({ payload }: { payload: ExplorerPayload }) {
  const { evidence } = payload;
  return (
    <div className="grid gap-4 lg:grid-cols-3">
      <div className="rounded-3xl border border-white/5 bg-white/[0.02] p-5">
        <div className="text-[10px] uppercase tracking-[0.16em] text-slate-500">Claim</div>
        <p className="mt-2 text-sm leading-relaxed text-slate-200">
          {evidence.claim.statement}
        </p>
      </div>
      <div className="rounded-3xl border border-white/5 bg-white/[0.02] p-5">
        <div className="flex items-center gap-2 text-[10px] uppercase tracking-[0.16em] text-slate-500">
          <ShieldIcon className="size-3.5" />
          Reality
        </div>
        <p className="mt-2 text-sm leading-relaxed text-slate-200">
          {evidence.artifact.artifact_type} · {evidence.artifact.status}
        </p>
      </div>
      <div className="rounded-3xl border border-blue-500/15 bg-blue-500/[0.04] p-5">
        <div className="text-[10px] uppercase tracking-[0.16em] text-blue-300">Diff</div>
        <div className="mt-2 flex items-center gap-2 font-mono text-sm text-slate-200">
          <span className="text-red-300">{formatValue(evidence.diff.expected)}</span>
          <span className="text-slate-500">→</span>
          <span className="text-emerald-300">{formatValue(evidence.diff.actual)}</span>
        </div>
        <p className="mt-2 text-[11px] text-slate-400">{evidence.diff.difference}</p>
      </div>
      <div className="rounded-3xl border border-emerald-500/15 bg-emerald-500/[0.03] p-5 lg:col-span-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-[10px] uppercase tracking-[0.16em] text-emerald-300">
            <CheckIcon className="size-3.5" />
            Confidence
          </div>
          <span className="text-lg font-semibold text-emerald-300">
            {Math.round(evidence.confidence * 100)}%
          </span>
        </div>
        <p className="mt-2 text-[11px] leading-relaxed text-slate-400">
          Direct artifact comparison. The claim references{" "}
          {formatValue(evidence.diff.expected)}; reality shows{" "}
          {formatValue(evidence.diff.actual)}.
        </p>
      </div>
    </div>
  );
}
