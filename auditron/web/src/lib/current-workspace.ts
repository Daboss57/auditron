import { cookies } from "next/headers";

export const DEFAULT_WORKSPACE = process.env.LEDGER_WORKSPACE ?? "acme";
export const WORKSPACE_COOKIE = "ledger-workspace";

export async function getCurrentWorkspaceSlug(): Promise<string> {
  const cookieStore = await cookies();
  return cookieStore.get(WORKSPACE_COOKIE)?.value ?? DEFAULT_WORKSPACE;
}

export function isDemoWorkspace(slug: string): boolean {
  return slug === DEFAULT_WORKSPACE;
}