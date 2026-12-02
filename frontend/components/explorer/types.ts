export type ExplorerCluster = {
  cluster_id: string;
  name: string;
  failure_type: string;
  source: string;
  reason_code?: string | null;
  failure_count: number;
  severity: string;
  severity_score: number;
  affected_entities: number;
  root_cause: string;
};

export type ExplorerEvidence = {
  evidence_id: string;
  claim: { statement: string; source: string };
  artifact: { artifact_type: string; status: string; details: Record<string, unknown> };
  diff: { diff_type: string; expected: unknown; actual: unknown; difference: string };
  summary: string;
  confidence: number;
  levels: { executive: string; engineer: string; raw: string };
  evidence?: Array<Record<string, unknown>>;
  failure_count?: number;
  affected_entities?: number;
};

export type ExplorerRootCause = {
  root_cause_id: string;
  category: string;
  description: string;
  confidence: number;
  confidence_band: string;
  label: string;
  investigation_trail: string[];
};

export type ExplorerRecommendation = {
  recommendation_id: string;
  title: string;
  location: string;
  location_confidence?: number;
  confidence: number;
  priority: string;
  prompt: string;
  patch_preview: string;
  patch_label: string;
  verification_steps: string[];
  alternative_fixes?: Array<{ title: string; location: string; confidence: number }>;
  alternatives?: Array<{ title: string; location: string; confidence: number }>;
  locations?: Array<{ location: string; confidence: number; reason: string }>;
  implementation_risk?: string;
  blast_radius?: string;
  estimated_effort?: string;
};

export type ExplorerExample = {
  failure_id: string;
  claim_id: string;
  claim_type: string;
  claim_text: string;
  summary: string;
  source: string;
  reason_code?: string | null;
  severity: string;
  confidence: number;
};

export type ExplorerTimelinePoint = {
  label: string;
  count: number;
};

export type ExplorerPayload = {
  cluster: ExplorerCluster;
  evidence: ExplorerEvidence;
  root_cause: ExplorerRootCause;
  recommendation: ExplorerRecommendation;
  examples: ExplorerExample[];
  timeline: ExplorerTimelinePoint[];
  first_seen: string;
  last_seen: string;
};
