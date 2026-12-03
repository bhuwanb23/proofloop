"use client";

import { useState } from "react";
import type { Recommendation } from "@/components/dashboard/types";
import {
  ArrowRightIcon,
  CheckIcon,
  CopyIcon,
  WrenchIcon,
} from "@/components/dashboard/icons";

export function FixCard({ recommendation }: { recommendation?: Recommendation }) {
  const [copied, setCopied] = useState(false);

  async function copyPrompt() {
    if (!recommendation) return;
    try {
      await navigator.clipboard.writeText(recommendation.prompt);
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      setCopied(false);
    }
  }

  return (
    <section className="rounded-3xl border border-white/5 bg-white/[0.02] p-5 sm:p-6">
      <div className="flex items-center gap-2">
        <WrenchIcon className="size-4 text-blue-300" />
        <h2 className="text-sm font-semibold text-white">Recommended Fix</h2>
        {recommendation && (
          <span className="ml-auto rounded-full border border-blue-500/20 bg-blue-500/10 px-2 py-1 text-[10px] font-semibold uppercase tracking-wide text-blue-300">
            {recommendation.priority}
          </span>
        )}
      </div>

      <p className="mt-4 text-[15px] font-medium leading-snug text-white">
        {recommendation?.title ?? "No fix recommendations available."}
      </p>

      {recommendation && (
        <>
          <div className="mt-3 flex flex-wrap items-center gap-2 text-[11px]">
            <span className="rounded-md border border-white/5 bg-slate-950 px-2 py-1 font-mono text-slate-300">
              {recommendation.location}
            </span>
            <span className="text-slate-500">
              {Math.round(recommendation.confidence * 100)}% confidence
            </span>
          </div>

          <div className="mt-4 overflow-hidden rounded-2xl border border-white/5 bg-slate-950">
            <div className="flex items-center justify-between border-b border-white/5 px-3 py-2">
              <span className="text-[10px] uppercase tracking-[0.16em] text-slate-500">
                Patch Preview
              </span>
              <span className="text-[10px] text-slate-600">
                {recommendation.patch_label}
              </span>
            </div>
            <pre className="overflow-x-auto p-3 text-[11px] leading-relaxed text-slate-300">
              {recommendation.patch_preview}
            </pre>
          </div>

          <div className="mt-3 space-y-1.5">
            {recommendation.verification_steps.slice(0, 3).map((step) => (
              <div key={step} className="flex items-start gap-2 text-[11px] text-slate-400">
                <CheckIcon className="mt-0.5 size-3 shrink-0 text-emerald-400" />
                <span>{step}</span>
              </div>
            ))}
          </div>

          <div className="mt-4 flex items-center gap-2">
            <button
              type="button"
              onClick={copyPrompt}
              className="inline-flex items-center gap-2 rounded-xl bg-blue-500 px-3 py-2 text-xs font-semibold text-white shadow-lg shadow-blue-500/20 transition hover:bg-blue-400"
            >
              {copied ? <CheckIcon className="size-3.5" /> : <CopyIcon className="size-3.5" />}
              {copied ? "Copied" : "Copy prompt for Claude Code"}
            </button>
            <button
              type="button"
              className="inline-flex items-center gap-1 rounded-xl border border-white/10 px-3 py-2 text-xs font-medium text-slate-300 transition hover:bg-white/5"
            >
              View full fix
              <ArrowRightIcon className="size-3.5" />
            </button>
          </div>
        </>
      )}
    </section>
  );
}
