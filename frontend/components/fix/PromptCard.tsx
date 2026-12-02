"use client";

import { useState } from "react";

import type { ExplorerRecommendation } from "@/components/explorer/types";
import { CheckIcon, CopyIcon, SparkIcon } from "@/components/dashboard/icons";

export function PromptCard({
  recommendation,
}: {
  recommendation: ExplorerRecommendation;
}) {
  const [copied, setCopied] = useState(false);

  async function copy() {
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
      <div className="flex flex-wrap items-center gap-2">
        <SparkIcon className="size-4 text-blue-300" />
        <h2 className="text-sm font-semibold text-white">AI Execution Prompt</h2>
        <button
          type="button"
          onClick={copy}
          className="ml-auto inline-flex items-center gap-1.5 rounded-lg bg-blue-500 px-2.5 py-1.5 text-[11px] font-semibold text-white transition hover:bg-blue-400"
        >
          {copied ? <CheckIcon className="size-3" /> : <CopyIcon className="size-3" />}
          {copied ? "Copied" : "Copy prompt"}
        </button>
      </div>

      <div className="mt-2 flex flex-wrap gap-1.5 text-[10px] text-slate-500">
        {["Claude Code", "Cursor", "Codex", "Gemini Code Assist"].map((tool) => (
          <span
            key={tool}
            className="rounded-md border border-white/5 bg-white/[0.02] px-2 py-1"
          >
            {tool}
          </span>
        ))}
      </div>

      <pre className="mt-3 max-h-72 overflow-auto whitespace-pre-wrap rounded-2xl border border-white/5 bg-slate-950 p-4 text-[11px] leading-relaxed text-slate-300">
        {recommendation.prompt}
      </pre>
    </section>
  );
}
