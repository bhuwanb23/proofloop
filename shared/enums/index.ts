export const VerificationStatus = {
  VERIFIED: "VERIFIED",
  FAILED: "FAILED",
  PARTIAL: "PARTIAL",
  STALE: "STALE",
  UNKNOWN: "UNKNOWN",
} as const;

export type VerificationStatus =
  (typeof VerificationStatus)[keyof typeof VerificationStatus];

export const FailureType = {
  MISSING_ARTIFACT: "MISSING_ARTIFACT",
  WRONG_ARTIFACT: "WRONG_ARTIFACT",
  PARTIAL_COMPLETION: "PARTIAL_COMPLETION",
  POLICY_MISMATCH: "POLICY_MISMATCH",
  STATE_DRIFT: "STATE_DRIFT",
  STALE_ARTIFACT: "STALE_ARTIFACT",
} as const;

export type FailureType = (typeof FailureType)[keyof typeof FailureType];

export const GapType = {
  NONE: "none",
  MISSING: "missing",
  WRONG: "wrong",
  PARTIAL: "partial",
  POLICY_MISMATCH: "policy_mismatch",
  STATE_DRIFT: "state_drift",
  STALE: "stale",
} as const;

export type GapType = (typeof GapType)[keyof typeof GapType];

export const ClaimType = {
  REFUND: "refund",
  NOTIFICATION: "notification",
  FILE_CHANGE: "file_change",
  POLICY_APPLY: "policy_apply",
  OTHER: "other",
} as const;

export type ClaimType = (typeof ClaimType)[keyof typeof ClaimType];

export const SeverityBand = {
  CRITICAL: "Critical",
  HIGH: "High",
  MEDIUM: "Medium",
  LOW: "Low",
} as const;

export type SeverityBand = (typeof SeverityBand)[keyof typeof SeverityBand];
