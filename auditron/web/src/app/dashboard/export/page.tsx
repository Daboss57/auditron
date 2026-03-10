import { ExportClient } from "@/components/dashboard/export-client";
import { getCurrentWorkspaceSlug } from "@/lib/current-workspace";

export const dynamic = "force-dynamic";

export default async function ExportPage() {
  const currentWorkspaceSlug = await getCurrentWorkspaceSlug();
  return <ExportClient initialWorkspace={currentWorkspaceSlug} />;
}
