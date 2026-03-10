import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { FileBarChart, ShieldCheck } from "lucide-react";
import { bootstrapDemoData, getSOC2Preview } from "@/lib/api";
import { demoReport } from "@/lib/demo-data";
import { getCurrentWorkspaceSlug, isDemoWorkspace } from "@/lib/current-workspace";

export const dynamic = "force-dynamic";

export default async function ReportsPage() {
  const workspaceSlug = await getCurrentWorkspaceSlug();
  let report: Record<string, unknown> | null = demoReport;
  if (isDemoWorkspace(workspaceSlug)) {
    try {
      await bootstrapDemoData();
    } catch {}
  }

  try {
    report = await getSOC2Preview(workspaceSlug);
  } catch {
    // keep demo fallback visible
  }

  const controls = report
    ? Object.entries(
        (report as {
          controls: Record<
            string,
            { control: { id: string; name: string }; evidence_count: number }
          >;
        }).controls,
      )
    : null;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">SOC 2 Reports</h2>
        <p className="text-muted-foreground">
          Evidence mapping across Trust Service Criteria for {workspaceSlug}.
        </p>
      </div>

      {!controls ? (
        <Card>
          <CardContent className="py-12 text-center text-muted-foreground">
            Connect the backend to see SOC 2 evidence mapping.
          </CardContent>
        </Card>
      ) : (
        <>
          {/* Chain integrity */}
          <Card>
            <CardHeader className="flex flex-row items-center gap-3">
              <ShieldCheck className="h-5 w-5 text-primary" />
              <CardTitle>Chain Integrity</CardTitle>
            </CardHeader>
            <CardContent>
              {(report as { chain_integrity?: { verified?: boolean } })
                ?.chain_integrity?.verified ? (
                <Badge variant="success">
                  All hashes verified — chain intact
                </Badge>
              ) : (
                <Badge variant="destructive">Chain verification failed</Badge>
              )}
            </CardContent>
          </Card>

          {/* Controls grid */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {controls.map(([controlId, entry]) => (
              <Card key={controlId}>
                <CardHeader className="flex flex-row items-center gap-3 pb-2">
                  <FileBarChart className="h-5 w-5 text-primary" />
                  <div>
                    <CardTitle className="text-sm">{controlId}</CardTitle>
                    <p className="text-xs text-muted-foreground">
                      {entry.control.name}
                    </p>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="text-2xl font-bold">{entry.evidence_count}</div>
                  <p className="text-xs text-muted-foreground">
                    evidence entries
                  </p>
                </CardContent>
              </Card>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
