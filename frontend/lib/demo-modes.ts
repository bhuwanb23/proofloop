export type DemoMode = "healthy" | "drift" | "fixed";

export type DemoPreset = {
  mode: DemoMode;
  label: string;
  trace: string;
  afterTrace: string;
  affectedCount: number;
  showImprovement: boolean;
};

/**
 * Stage 7.3 demo presets. Every preset is served from a local file under
 * `public/demo/traces` and never calls an external service.
 */
export const DEMO_PRESETS: Record<DemoMode, DemoPreset> = {
  healthy: {
    mode: "healthy",
    label: "Healthy system",
    trace: "/demo/traces/healthy.json",
    afterTrace: "/demo/traces/healthy.json",
    affectedCount: 0,
    showImprovement: false,
  },
  drift: {
    mode: "drift",
    label: "Policy drift",
    trace: "/demo/traces/policy_drift.json",
    afterTrace: "/demo/traces/policy_drift_after.json",
    affectedCount: 386,
    showImprovement: true,
  },
  fixed: {
    mode: "fixed",
    label: "Post-fix",
    trace: "/demo/traces/policy_drift.json",
    afterTrace: "/demo/traces/policy_drift_after.json",
    affectedCount: 16,
    showImprovement: true,
  },
};

export const DEFAULT_DEMO_MODE: DemoMode = "drift";

export function modeFromSearch(search: string): DemoMode {
  const value = new URLSearchParams(search).get("mode")?.toLowerCase();
  if (value === "healthy" || value === "fixed") return value;
  return DEFAULT_DEMO_MODE;
}
