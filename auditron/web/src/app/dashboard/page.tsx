import {
  Activity,
  Bot,
  CalendarCheck,
  ShieldCheck,
  Link2,
} from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { bootstrapDemoData, getStats, getChartData } from "@/lib/api";
import {
  ActivityChart,
  ActionTypesChart,
  AgentsChart,
} from "@/components/charts";
import { demoChartData, demoStats } from "@/lib/demo-data";
import { getCurrentWorkspaceSlug, isDemoWorkspace } from "@/lib/current-workspace";
import { SendTestActionButton } from "@/components/dashboard/send-test-action-button";

export const dynamic = "force-dynamic";

export default async function DashboardOverview() {
  const workspaceSlug = await getCurrentWorkspaceSlug();
  let stats = demoStats;
  let chartData = demoChartData;
  if (isDemoWorkspace(workspaceSlug)) {
    try {
      await bootstrapDemoData();
    } catch {}
  }

  try {
    const [liveStats, liveChartData] = await Promise.all([
      getStats(workspaceSlug),
      getChartData(workspaceSlug),
    ]);
    stats = liveStats;
    chartData = liveChartData;
  } catch {
    // keep demo fallback visible
  }

  const cards = [
    {
      title: "Total Actions",
      value: stats?.total_actions ?? "—",
      icon: Activity,
    },
    {
      title: "Agents Monitored",
      value: stats?.total_agents ?? "—",
      icon: Bot,
    },
    {
      title: "Today",
      value: stats?.actions_today ?? "—",
      icon: CalendarCheck,
    },
    {
      title: "Pending Approvals",
      value: stats?.pending_approvals ?? 0,
      icon: ShieldCheck,
    },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Overview</h2>
        <p className="text-muted-foreground">
          Real-time compliance metrics for {workspaceSlug}.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Quick verification</CardTitle>
        </CardHeader>
        <CardContent>
          <SendTestActionButton workspaceSlug={workspaceSlug} />
        </CardContent>
      </Card>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map((c) => (
          <Card key={c.title}>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-sm font-medium text-muted-foreground">
                {c.title}
              </CardTitle>
              <c.icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-3xl font-bold">{c.value}</div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts */}
      <>
        <ActivityChart data={chartData.daily_activity} />
        <div className="grid gap-4 lg:grid-cols-2">
          <ActionTypesChart data={chartData.action_types} />
          <AgentsChart data={chartData.agents} />
        </div>
      </>

      {/* Chain integrity */}
      <Card>
        <CardHeader className="flex flex-row items-center gap-3">
          <Link2 className="h-5 w-5 text-primary" />
          <CardTitle>Chain Integrity</CardTitle>
        </CardHeader>
        <CardContent>
          {stats?.chain_verified === true ? (
            <Badge variant="success">Verified — all hashes valid</Badge>
          ) : stats?.chain_verified === false ? (
            <Badge variant="destructive">
              Integrity check failed — chain broken
            </Badge>
          ) : (
            <Badge variant="outline">
              Connect backend to verify chain
            </Badge>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
