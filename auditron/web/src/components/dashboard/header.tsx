"use client";

import { UserButton } from "@clerk/nextjs";
import type { Workspace } from "@/lib/api";
import { WorkspaceSwitcher } from "@/components/dashboard/workspace-switcher";

export function DashboardHeader({
  currentWorkspaceSlug,
  workspaces,
}: {
  currentWorkspaceSlug: string;
  workspaces: Workspace[];
}) {
  return (
    <header className="flex h-16 items-center justify-between border-b border-border/50 bg-card/30 px-6 backdrop-blur-sm">
      <div>
        <h1 className="text-lg font-semibold">Dashboard</h1>
        <p className="text-xs text-muted-foreground">Workspace: {currentWorkspaceSlug}</p>
      </div>
      <div className="flex items-center gap-3">
        <WorkspaceSwitcher currentWorkspaceSlug={currentWorkspaceSlug} workspaces={workspaces} />
        <UserButton afterSignOutUrl="/" />
      </div>
    </header>
  );
}
