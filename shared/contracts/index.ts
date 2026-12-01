import type { Claim, FailureMode, FixSuggestion, VerificationResult } from "../types";

export type CreateRunRequest = {
  name: string;
  source: "upload" | "demo";
  trace?: Record<string, unknown>;
};

export type CreateRunResponse = {
  runId: string;
  name: string;
  status: string;
  source: string;
  timestamp: string;
};

export type ExtractClaimsRequest = {
  runId: string;
};

export type ExtractClaimsResponse = {
  runId: string;
  claims: Claim[];
};

export type VerifyRequest = {
  runId: string;
  artifactSources?: Array<"stripe" | "git" | "policy">;
};

export type VerifyMetrics = {
  claimsProcessed: number;
  verified: number;
  failed: number;
  unknown: number;
  impactScore: number;
};

export type VerifyResponse = {
  runId: string;
  status: string;
  metrics: VerifyMetrics;
  results: VerificationResult[];
  failures: FailureMode[];
};

export type FailureListResponse = {
  failures: FailureMode[];
  nextCursor?: string | null;
};

export type SuggestionsResponse = {
  failureId: string;
  suggestions: FixSuggestion[];
};

export type ErrorResponse = {
  error: {
    code: string;
    message: string;
    details?: Record<string, unknown>;
  };
};
