import { bootstrapDemoData, getActions } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { demoActions } from "@/lib/demo-data";
import { getCurrentWorkspaceSlug, isDemoWorkspace } from "@/lib/current-workspace";

export const dynamic = "force-dynamic";

export default async function ReplayPage() {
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
        <h2 className="text-2xl font-bold">Replay</h2>
        <p className="text-muted-foreground">
          Step through the sequential timeline of agent activity in {workspaceSlug}.
        </p>
      </div>

      {actions.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center text-muted-foreground">
            Nothing to replay yet. Actions will appear here once logged.
          </CardContent>
        </Card>
      ) : (
        <div className="relative ml-4">
          {/* Vertical line */}
          <div className="absolute left-3 top-0 h-full w-px bg-border" />

          <div className="space-y-6">
            {actions.map((a, i) => (
              <div key={a.id} className="relative pl-10">
                {/* Dot */}
                <div
                  className={`absolute left-1.5 top-1 h-3.5 w-3.5 rounded-full border-2 ${
                    a.approval_status === "approved"
                      ? "border-emerald-500 bg-emerald-500/20"
                      : a.approval_status === "denied"
                        ? "border-red-500 bg-red-500/20"
                        : "border-blue-500 bg-blue-500/20"
                  }`}
                />

                <Card className="transition-colors hover:border-primary/20">
                  <CardContent className="p-4">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-3">
                        <span className="text-xs font-medium text-muted-foreground">
                          #{i + 1}
                        </span>
                        <Badge variant="outline" className="font-mono text-xs">
                          {a.action_type}
                        </Badge>
                        <span className="text-sm font-medium">
                          {a.agent_id}
                        </span>
                      </div>
                      <div className="flex items-center gap-2">
                        <Badge
                          variant={
                            a.approval_status === "approved"
                              ? "success"
                              : a.approval_status === "denied"
                                ? "destructive"
                                : "outline"
                          }
                        >
                          {a.approval_status ?? "logged"}
                        </Badge>
                        <span className="text-xs text-muted-foreground">
                          {new Date(a.created_at).toLocaleString()}
                        </span>
                      </div>
                    </div>

                    {/* Expandable detail */}
                    {(a.context || a.output) && (
                      <div className="mt-3 space-y-2 border-t border-border/40 pt-3">
                        {a.context && (
                          <div>
                            <span className="text-xs font-medium text-muted-foreground">
                              Context
                            </span>
                            <pre className="mt-1 rounded-lg bg-muted/30 p-2 text-xs">
                              {JSON.stringify(a.context, null, 2)}
                            </pre>
                          </div>
                        )}
                        {a.output && (
                          <div>
                            <span className="text-xs font-medium text-muted-foreground">
                              Output
                            </span>
                            <pre className="mt-1 rounded-lg bg-muted/30 p-2 text-xs">
                              {JSON.stringify(a.output, null, 2)}
                            </pre>
                          </div>
                        )}
                      </div>
                    )}
                  </CardContent>
                </Card>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
