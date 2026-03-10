import { NextResponse } from "next/server";
import { ledgerAdminFetch } from "@/lib/server/ledger-admin";

export async function POST(request: Request) {
  const body = (await request.json()) as { workspaceSlug?: string; name?: string };
  if (!body.workspaceSlug || !body.name) {
    return NextResponse.json({ detail: "workspaceSlug and name are required" }, { status: 400 });
  }

  const response = await ledgerAdminFetch(
    `/api/v1/workspaces/${encodeURIComponent(body.workspaceSlug)}/api-keys`,
    {
      method: "POST",
      body: JSON.stringify({ name: body.name }),
    },
  );
  const payload = await response.json();
  return NextResponse.json(payload, { status: response.status });
}