export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type HealthPayload = {
  status: string;
  version: string;
  env: string;
  connectors: Record<string, string>;
  llm: string;
  db: string;
};

export async function getHealth(): Promise<HealthPayload> {
  const res = await fetch(`${API_BASE}/api/v1/health`, { cache: "no-store" });
  if (!res.ok) {
    throw new Error(`Health check failed: ${res.status}`);
  }
  return (await res.json()) as HealthPayload;
}
