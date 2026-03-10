"use client";

import { useRouter } from "next/navigation";
import { useTransition } from "react";
import type { Workspace } from "@/lib/api";

export function WorkspaceSwitcher({
  workspaces,
  currentWorkspaceSlug,
}: {
  workspaces: Workspace[];
  currentWorkspaceSlug: string;
}) {
  const router = useRouter();
  const [isPending, startTransition] = useTransition();

  async function handleChange(nextWorkspace: string) {
    await fetch("/api/onboarding/workspace", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ workspaceSlug: nextWorkspace }),
    });

    startTransition(() => {
      router.refresh();
    });
  }

  return (
    <select
      className="h-9 rounded-md border border-input bg-background px-3 text-sm"
      disabled={isPending || workspaces.length === 0}
      onChange={(event) => void handleChange(event.target.value)}
      value={currentWorkspaceSlug}
    >
      {workspaces.map((workspace) => (
        <option key={workspace.id} value={workspace.slug}>
          {workspace.display_name}
        </option>
      ))}
    </select>
  );
}