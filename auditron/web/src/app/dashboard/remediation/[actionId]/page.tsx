import { ArrowLeft, ShieldAlert } from "lucide-react";
import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getRollbackPlan } from "@/lib/api";
import { getCurrentWorkspaceSlug } from "@/lib/current-workspace";
import { RollbackStatusBadge } from "@/components/dashboard/rollback-status-badge";
import { RollbackButton } from "@/components/dashboard/rollback-button";

export const dynamic = "force-dynamic";

export default async function RemediationDetailPage({
  params,
}: {
  params: Promise<{ actionId: string }>;
}) {
  const { actionId } = await params;
  const workspaceSlug = await getCurrentWorkspaceSlug();
  const plan = await getRollbackPlan(workspaceSlug, actionId);

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Link href="/dashboard/remediation" className="text-sm text-muted-foreground hover:text-foreground">
          <span className="inline-flex items-center gap-2">
            <ArrowLeft className="h-4 w-4" />
            Back to registry
          </span>
        </Link>
      </div>

      <div>
        <h2 className="text-2xl font-bold">Incident remediation</h2>
        <p className="text-muted-foreground">
          Review what can be undone for action {actionId.slice(0, 8)} in {workspaceSlug}.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="flex items-center gap-3 text-base">
            <Badge variant="outline" className="font-mono text-xs">
              {plan.action.action_type}
            </Badge>
            <RollbackStatusBadge status={plan.rollback_status} />
            {plan.rollback_requires_approval ? (
              <Badge variant="warning" className="gap-1">
                <ShieldAlert className="h-3 w-3" />
                approval guardrail
              </Badge>
            ) : null}
          </CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid gap-4 md:grid-cols-2">
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Agent</p>
              <p className="mt-1 text-sm">{plan.action.agent_id}</p>
            </div>
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Target</p>
              <p className="mt-1 text-sm">{plan.action.action_target ?? "n/a"}</p>
            </div>
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Rollback reference</p>
              <p className="mt-1 text-sm">{plan.rollback_reference ?? "n/a"}</p>
            </div>
            <div>
              <p className="text-xs font-medium uppercase tracking-wide text-muted-foreground">Created</p>
              <p className="mt-1 text-sm">{new Date(plan.action.created_at).toLocaleString()}</p>
            </div>
          </div>

          <div className="rounded-lg border border-border/60 bg-muted/20 p-4 text-sm text-muted-foreground">
            {plan.reason}
          </div>

          <div className="grid gap-4 lg:grid-cols-2">
            <div>
              <p className="mb-2 text-sm font-medium">Context</p>
              <pre className="overflow-x-auto rounded-lg bg-muted/30 p-3 text-xs">
                {JSON.stringify(plan.action.context, null, 2)}
              </pre>
            </div>
            <div>
              <p className="mb-2 text-sm font-medium">Output</p>
              <pre className="overflow-x-auto rounded-lg bg-muted/30 p-3 text-xs">
                {JSON.stringify(plan.action.output, null, 2)}
              </pre>
            </div>
          </div>

          {plan.can_rollback ? (
            <RollbackButton workspaceSlug={workspaceSlug} actionId={actionId} />
          ) : null}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Related rollback events</CardTitle>
        </CardHeader>
        <CardContent>
          {plan.related_actions.length === 0 ? (
            <p className="text-sm text-muted-foreground">No rollback events recorded yet.</p>
          ) : (
            <div className="space-y-3">
              {plan.related_actions.map((action) => (
                <div key={action.id} className="rounded-lg border border-border/60 p-3">
                  <div className="flex items-center gap-2">
                    <Badge variant="outline" className="font-mono text-xs">{action.action_type}</Badge>
                    <Badge variant={action.approval_status === "approved" ? "success" : action.approval_status === "pending_approval" ? "warning" : "outline"}>
                      {action.approval_status ?? "n/a"}
                    </Badge>
                  </div>
                  <p className="mt-2 text-xs text-muted-foreground">{new Date(action.created_at).toLocaleString()}</p>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}