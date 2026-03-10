import Link from "next/link";
import { RotateCcw, ShieldAlert } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getRollbackManifest } from "@/lib/api";
import { getCurrentWorkspaceSlug } from "@/lib/current-workspace";
import { RollbackStatusBadge } from "@/components/dashboard/rollback-status-badge";

export const dynamic = "force-dynamic";

export default async function RemediationPage() {
  const workspaceSlug = await getCurrentWorkspaceSlug();
  let manifest = null;
  try {
    manifest = await getRollbackManifest(workspaceSlug);
  } catch {}

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Rollback Registry</h2>
        <p className="text-muted-foreground">
          Review what can be undone in {workspaceSlug} and launch compensating stubs.
        </p>
      </div>

      {!manifest || manifest.items.length === 0 ? (
        <Card>
          <CardContent className="py-12 text-center text-muted-foreground">
            No reversible actions are available yet.
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          <Card>
            <CardHeader className="flex flex-row items-center gap-3">
              <RotateCcw className="h-5 w-5 text-primary" />
              <CardTitle className="text-base">
                {manifest.reversible_count} reversible actions tracked
              </CardTitle>
            </CardHeader>
          </Card>

          <div className="grid gap-4">
            {manifest.items.map((item) => (
              <Link key={item.action_id} href={`/dashboard/remediation/${item.action_id}`}>
                <Card className="transition-colors hover:border-primary/30">
                  <CardContent className="flex flex-wrap items-center justify-between gap-4 p-5">
                    <div className="space-y-2">
                      <div className="flex items-center gap-2">
                        <Badge variant="outline" className="font-mono text-xs">
                          {item.action_type}
                        </Badge>
                        <RollbackStatusBadge status={item.rollback_status} />
                        {item.rollback_requires_approval ? (
                          <Badge variant="warning" className="gap-1">
                            <ShieldAlert className="h-3 w-3" />
                            guarded
                          </Badge>
                        ) : null}
                      </div>
                      <div className="text-sm font-medium">{item.agent_id}</div>
                      <div className="text-xs text-muted-foreground">
                        {item.action_target ?? item.rollback_reference ?? "No target"}
                      </div>
                    </div>
                    <div className="text-right text-xs text-muted-foreground">
                      <div>{new Date(item.created_at).toLocaleString()}</div>
                      <div>{item.rollback_reference ?? "No rollback reference"}</div>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}