import { Sidebar } from "@/components/dashboard/sidebar";
import { DashboardHeader } from "@/components/dashboard/header";
import { getWorkspaces, type Workspace } from "@/lib/api";
import { getCurrentWorkspaceSlug } from "@/lib/current-workspace";

export default async function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const currentWorkspaceSlug = await getCurrentWorkspaceSlug();
  let workspaces: Workspace[] = [];
  try {
    workspaces = (await getWorkspaces()).workspaces;
  } catch {}

  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar />
      <div className="flex flex-1 flex-col overflow-hidden">
        <DashboardHeader currentWorkspaceSlug={currentWorkspaceSlug} workspaces={workspaces} />
        <main className="flex-1 overflow-y-auto p-6">{children}</main>
      </div>
    </div>
  );
}
