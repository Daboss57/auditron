import { cookies } from "next/headers";
import { NextResponse } from "next/server";
import { WORKSPACE_COOKIE } from "@/lib/current-workspace";

export async function POST(request: Request) {
  const body = (await request.json()) as { workspaceSlug?: string };
  if (!body.workspaceSlug) {
    return NextResponse.json({ detail: "workspaceSlug is required" }, { status: 400 });
  }

  const cookieStore = await cookies();
  cookieStore.set(WORKSPACE_COOKIE, body.workspaceSlug, { httpOnly: false, path: "/" });
  return NextResponse.json({ workspaceSlug: body.workspaceSlug });
}