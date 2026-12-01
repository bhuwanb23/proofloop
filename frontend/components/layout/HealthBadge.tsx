"use client";

import { useHealth } from "@/hooks/useHealth";

export function HealthBadge() {
  const { loading, health, error } = useHealth();

  if (loading) {
    return <span className="text-sm text-slate-400">Checking backend…</span>;
  }

  if (error || !health) {
    return (
      <span className="text-sm text-critical">
        Backend offline{error ? ` — ${error}` : ""}
      </span>
    );
  }

  return (
    <span className="text-sm text-low">
      Backend {health.status} · v{health.version} · db {health.db}
    </span>
  );
}
