export type Cluster = {
  cluster_id: string;
  name: string;
  failure_type?: string;
  source?: string;
  failure_count: number;
  severity: string;
  affected_entities: number;
  root_cause: string;
  confidence?: number;
};

export type RootCause = {
  cluster_id: string;
  category: string;
  description: string;
  confidence: number;
  confidence_band: string;
  label: string;
  investigation_trail?: string[];
};

export type Recommendation = {
  cluster_id: string;
  priority: string;
  title: string;
  location: string;
  location_confidence?: number;
  confidence: number;
  prompt: string;
  patch_preview: string;
  patch_label: string;
  verification_steps: string[];
};

export type ReverifyReport = {
  cluster: string;
  before_count: number;
  after_count: number;
  improvement_percent: number;
  improvement_band: string;
  severity_before: string;
  severity_after: string;
  blast_radius_before: number;
  blast_radius_after: number;
  status: string;
  executive_summary: string;
};

export function severityTone(severity?: string) {
  switch (severity) {
    case "Critical":
      return {
        text: "text-red-300",
        badge: "border-red-500/30 bg-red-500/10 text-red-300",
        dot: "bg-red-400",
        glow: "shadow-[0_0_80px_-20px_rgba(239,68,68,0.55)]",
        ring: "#f87171",
      };
    case "High":
      return {
        text: "text-orange-300",
        badge: "border-orange-500/30 bg-orange-500/10 text-orange-300",
        dot: "bg-orange-400",
        glow: "shadow-[0_0_80px_-20px_rgba(249,115,22,0.45)]",
        ring: "#fb923c",
      };
    case "Medium":
      return {
        text: "text-yellow-300",
        badge: "border-yellow-500/30 bg-yellow-500/10 text-yellow-300",
        dot: "bg-yellow-400",
        glow: "shadow-[0_0_80px_-20px_rgba(234,179,8,0.4)]",
        ring: "#facc15",
      };
    default:
      return {
        text: "text-emerald-300",
        badge: "border-emerald-500/30 bg-emerald-500/10 text-emerald-300",
        dot: "bg-emerald-400",
        glow: "shadow-[0_0_80px_-20px_rgba(16,185,129,0.4)]",
        ring: "#34d399",
      };
  }
}
