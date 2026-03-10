import { NextResponse } from "next/server";
import { ledgerAdminFetch } from "@/lib/server/ledger-admin";

export async function POST(request: Request) {
  const body = (await request.json()) as { workspaceSlug?: string };
  if (!body.workspaceSlug) {
    return NextResponse.json({ detail: "workspaceSlug is required" }, { status: 400 });
  }

  const response = await ledgerAdminFetch(
    `/api/v1/workspaces/${encodeURIComponent(body.workspaceSlug)}/actions`,
    {
      method: "POST",
      body: JSON.stringify({
        trace_id: `onboarding-${Date.now()}`,
        agent_id: "ledger-quickstart",
        action_type: "quickstart.test",
        action_target: "workspace:onboarding",
        context: { source: "dashboard_onboarding" },
        output: { status: "ok" },
        metadata: { initiated_by: "ui" },
        reversible: false,
      }),
    },
  );

  const payload = await response.json();
  return NextResponse.json(
    {
      ...payload,
      message: response.ok ? "Test action logged. Check the Actions page." : payload.detail ?? "Failed to log test action.",
    },
    { status: response.status },
  );
}