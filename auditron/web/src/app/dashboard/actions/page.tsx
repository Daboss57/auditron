import { bootstrapDemoData, getActions } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { demoActions } from "@/lib/demo-data";
import { getCurrentWorkspaceSlug, isDemoWorkspace } from "@/lib/current-workspace";

export const dynamic = "force-dynamic";

export default async function ActionsPage() {
  const workspaceSlug = await getCurrentWorkspaceSlug();
  let actions: Awaited<ReturnType<typeof getActions>> = demoActions;
  if (isDemoWorkspace(workspaceSlug)) {
    try {
      await bootstrapDemoData();
    } catch {}
  }

  try {
    actions = await getActions(workspaceSlug);
  } catch {
    // keep demo fallback visible
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Actions</h2>
        <p className="text-muted-foreground">
          Full audit log of every agent action in {workspaceSlug}.
        </p>
      </div>

      {actions.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center text-muted-foreground">
            No actions recorded yet. Start logging via the SDK.
          </CardContent>
        </Card>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-border/60">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-border/60 bg-muted/30 text-left">
                <th className="px-4 py-3 font-medium text-muted-foreground">
                  #
                </th>
                <th className="px-4 py-3 font-medium text-muted-foreground">
                  Agent
                </th>
                <th className="px-4 py-3 font-medium text-muted-foreground">
                  Action Type
                </th>
                <th className="px-4 py-3 font-medium text-muted-foreground">
                  Approval
                </th>
                <th className="px-4 py-3 font-medium text-muted-foreground">
                  Time
                </th>
                <th className="px-4 py-3 font-medium text-muted-foreground">
                  Hash
                </th>
              </tr>
            </thead>
            <tbody>
              {actions.map((a, i) => (
                <tr
                  key={a.id}
                  className="border-b border-border/40 transition-colors hover:bg-muted/20"
                >
                  <td className="px-4 py-3 font-mono text-xs text-muted-foreground">
                    {i + 1}
                  </td>
                  <td className="px-4 py-3 font-medium">{a.agent_id}</td>
                  <td className="px-4 py-3">
                    <Badge variant="outline" className="font-mono text-xs">
                      {a.action_type}
                    </Badge>
                  </td>
                  <td className="px-4 py-3">
                    <Badge
                      variant={
                        a.approval_status === "approved"
                          ? "success"
                          : a.approval_status === "denied"
                            ? "destructive"
                            : "outline"
                      }
                    >
                      {a.approval_status ?? "n/a"}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-xs text-muted-foreground">
                    {new Date(a.created_at).toLocaleString()}
                  </td>
                  <td className="px-4 py-3 font-mono text-xs text-muted-foreground">
                    {a.entry_hash?.slice(0, 12)}…
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
