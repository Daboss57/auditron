import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { WORKSPACE_COOKIE } from "@/lib/current-workspace";
import { ledgerAdminFetch } from "@/lib/server/ledger-admin";

export async function POST(request: Request) {
  const body = (await request.json()) as { slug?: string; displayName?: string };
  const response = await ledgerAdminFetch("/api/v1/workspaces", {
    method: "POST",
    body: JSON.stringify({ slug: body.slug, display_name: body.displayName }),
  });
  const payload = await response.json();
  if (!response.ok) {
    return NextResponse.json(payload, { status: response.status });
  }

  const cookieStore = await cookies();
  cookieStore.set(WORKSPACE_COOKIE, payload.slug, { httpOnly: false, path: "/" });
  return NextResponse.json(payload, { status: response.status });
}