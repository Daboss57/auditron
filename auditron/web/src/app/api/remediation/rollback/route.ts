import { NextResponse } from "next/server";
import { ledgerAdminFetch } from "@/lib/server/ledger-admin";

export async function POST(request: Request) {
  const body = (await request.json()) as {
    workspaceSlug?: string;
    actionId?: string;
    rationale?: string;
  };
  if (!body.workspaceSlug || !body.actionId) {
    return NextResponse.json(
      { detail: "workspaceSlug and actionId are required" },
      { status: 400 },
    );
  }

  const response = await ledgerAdminFetch(
    `/api/v1/workspaces/${encodeURIComponent(body.workspaceSlug)}/actions/${encodeURIComponent(body.actionId)}/rollback`,
    {
      method: "POST",
      body: JSON.stringify({ rationale: body.rationale ?? null }),
    },
  );
  const payload = await response.json();
  return NextResponse.json(payload, { status: response.status });
}