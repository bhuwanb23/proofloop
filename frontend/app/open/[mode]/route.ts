import { NextResponse, type NextRequest } from "next/server";

import { DEMO_PRESETS, modeFromSearch } from "@/lib/demo-modes";

const MODE_ALIASES: Record<string, string> = {
  healthy: "healthy",
  "policy-drift": "drift",
  fixed: "fixed",
};

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ mode: string }> },
) {
  const { mode } = await params;
  const alias = MODE_ALIASES[mode];
  const target = alias
    ? (alias as keyof typeof DEMO_PRESETS)
    : modeFromSearch(`?mode=${mode}`);
  return NextResponse.redirect(new URL(`/?mode=${target}`, request.url));
}
