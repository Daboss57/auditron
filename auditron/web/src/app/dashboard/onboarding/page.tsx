import { OnboardingClient } from "@/components/dashboard/onboarding-client";
import { getWorkspaceApiKeys, getWorkspaces, type Workspace, type WorkspaceApiKey } from "@/lib/api";
import { getCurrentWorkspaceSlug } from "@/lib/current-workspace";

export const dynamic = "force-dynamic";

export default async function OnboardingPage() {
  const currentWorkspaceSlug = await getCurrentWorkspaceSlug();
  let workspaces: Workspace[] = [];
  let apiKeys: WorkspaceApiKey[] = [];

  try {
    workspaces = (await getWorkspaces()).workspaces;
  } catch {}

  try {
    apiKeys = await getWorkspaceApiKeys(currentWorkspaceSlug);
  } catch {}

  return (
    <OnboardingClient
      currentWorkspaceSlug={currentWorkspaceSlug}
      workspaces={workspaces}
      apiKeys={apiKeys}
    />
  );
}