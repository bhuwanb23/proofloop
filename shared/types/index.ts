import type {
  ClaimType,
  FailureType,
  GapType,
  SeverityBand,
  VerificationStatus,
} from "../enums";

export type VerificationRun = {
  runId: string;
  name: string;
  timestamp: string;
  status: string;
  source: string;
  traceRef: string;
  metrics: Record<string, number>;
};

export type Claim = {
  claimId: string;
  runId: string;
  claimType: ClaimType;
  text: string;
  normalizedAction: string;
  sourceSpan: string;
  confidence: number;
  payload: Record<string, unknown>;
  status: string;
};

export type Artifact = {
  artifactId: string;
  artifactType: string;
  artifactSource: string;
  artifactData: Record<string, unknown>;
  normalized?: Record<string, unknown>;
  version?: string;
  timestamp: string;
};

export type VerificationResult = {
  resultId: string;
  runId: string;
  claimId: string;
  artifactId?: string | null;
  status: VerificationStatus;
  gapType: GapType;
  score: number;
  reason: string;
  evidence: Array<Record<string, unknown>>;
};

export type FailureMode = {
  failureId: string;
  runId: string;
  category: FailureType;
  name: string;
  severity: SeverityBand;
  severityScore: number;
  occurrences: number;
  impactScore: number;
  frequency: number;
  blastRadius: number;
  rootCause?: string | null;
  affectedClaimIds: string[];
};

export type FixSuggestion = {
  fixId: string;
  failureId: string;
  explanation: string;
  file?: string | null;
  line?: number | null;
  prompt?: string | null;
  patch?: string | null;
  confidence: number;
  applied: boolean;
};

export type HealthPayload = {
  status: string;
  version: string;
  env: string;
  connectors: Record<string, string>;
  llm: string;
  db: string;
};
