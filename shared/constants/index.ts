export const API_PREFIX = "/api/v1";

export const API_ROUTES = {
  health: `${API_PREFIX}/health`,
  runs: `${API_PREFIX}/runs`,
  claimsExtract: `${API_PREFIX}/claims/extract`,
  verify: `${API_PREFIX}/verify`,
  failures: `${API_PREFIX}/failures`,
  suggestions: (failureId: string) =>
    `${API_PREFIX}/suggestions/${failureId}`,
} as const;

export const DEFAULT_ARTIFACT_SOURCES = ["stripe", "git", "policy"] as const;

export const SEVERITY_THRESHOLDS = {
  critical: 400,
  high: 200,
  medium: 80,
} as const;

export const FAILURE_LABELS: Record<string, string> = {
  MISSING_ARTIFACT: "Missing artifact",
  WRONG_ARTIFACT: "Wrong artifact",
  PARTIAL_COMPLETION: "Partial completion",
  POLICY_MISMATCH: "Policy mismatch",
  STATE_DRIFT: "State drift",
  STALE_ARTIFACT: "Stale artifact",
};
