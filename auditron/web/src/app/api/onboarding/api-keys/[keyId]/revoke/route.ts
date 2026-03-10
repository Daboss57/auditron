import { NextResponse } from "next/server";
import { getCurrentWorkspaceSlug } from "@/lib/current-workspace";
import { ledgerAdminFetch } from "@/lib/server/ledger-admin";

export async function POST(
  _request: Request,
  context: { params: Promise<{ keyId: string }> },
) {
  const { keyId } = await context.params;
  const workspaceSlug = await getCurrentWorkspaceSlug();
  const response = await ledgerAdminFetch(
    `/api/v1/workspaces/${encodeURIComponent(workspaceSlug)}/api-keys/${encodeURIComponent(keyId)}/revoke`,
    { method: "POST" },
  );
  const payload = await response.json();
  return NextResponse.json(payload, { status: response.status });
}