/**
 * Server-side API client for the Ledger FastAPI backend.
 * Only import this in server components / API routes.
 */

const API_URL = process.env.LEDGER_API_URL || "http://localhost:8000";
const API_KEY = process.env.LEDGER_API_KEY || "local-dev-key";

async function api<T = unknown>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const url = `${API_URL}${path}`;
  const res = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      "x-api-key": API_KEY,
      ...options.headers,
    },
    cache: "no-store",
  });

  if (!res.ok) {
    throw new Error(`API ${res.status}: ${res.statusText}`);
  }

  return res.json() as Promise<T>;
}

// ── Types ───────────────────────────────────────────────────────────────

export interface Workspace {
  id: string;
  slug: string;
  display_name: string;
  created_at: string;
}

export interface WorkspaceApiKey {
  id: string;
  workspace_id: string;
  name: string;
  key_prefix: string;
  is_active: boolean;
  created_at: string;
  last_used_at: string | null;
}

export interface WorkspaceSelectionResponse {
  current_workspace_slug: string;
  workspaces: Workspace[];
}

export interface ActionLog {
  id: string;
  workspace_id: string;
  trace_id: string | null;
  parent_action_id: string | null;
  origin_instruction_id: string | null;
  agent_id: string;
  action_type: string;
  action_target: string | null;
  confidence_score: string | null;
  business_rule: string | null;
  context: Record<string, unknown>;
  output: Record<string, unknown>;
  metadata: Record<string, unknown>;
  reversible: boolean;
  rollback_reference: string | null;
  approval_status: string | null;
  approval_actor: string | null;
  approval_rationale: string | null;
  previous_entry_hash: string | null;
  entry_hash: string;
  signature: string;
  created_at: string;
}

export interface Stats {
  total_actions: number;
  total_agents: number;
  actions_today: number;
  pending_approvals: number;
  chain_verified: boolean;
}

export interface ReplayEvent {
  timestamp: string;
  agent_id: string;
  action_type: string;
  action_target: string | null;
  business_rule: string | null;
  approval_status: string | null;
  reversible: boolean;
  summary: {
    context: Record<string, unknown>;
    output: Record<string, unknown>;
    metadata: Record<string, unknown>;
  };
}

export interface RollbackManifestEntry {
  action_id: string;
  created_at: string;
  agent_id: string;
  action_type: string;
  action_target: string | null;
  business_rule: string | null;
  reversible: boolean;
  rollback_reference: string | null;
  approval_status: string | null;
  rollback_status:
    | "available"
    | "approval_required"
    | "approval_pending"
    | "executed"
    | "denied"
    | "not_supported";
  rollback_requires_approval: boolean;
  latest_rollback_action_id: string | null;
  latest_rollback_status: string | null;
}

export interface RollbackManifest {
  workspace_slug: string;
  reversible_count: number;
  items: RollbackManifestEntry[];
}

export interface RollbackPlan {
  workspace_slug: string;
  action: ActionLog;
  can_rollback: boolean;
  rollback_status: RollbackManifestEntry["rollback_status"];
  rollback_requires_approval: boolean;
  rollback_reference: string | null;
  reason: string;
  related_actions: ActionLog[];
}

// ── API Functions ───────────────────────────────────────────────────────

export async function getStats(slug: string): Promise<Stats> {
  return api<Stats>(`/api/v1/workspaces/${slug}/stats`);
}

export async function getWorkspaces(): Promise<WorkspaceSelectionResponse> {
  return api<WorkspaceSelectionResponse>(`/api/v1/workspaces`);
}

export async function getActions(
  slug: string,
  params?: { agent_id?: string; action_type?: string },
): Promise<ActionLog[]> {
  const searchParams = new URLSearchParams();
  if (params?.agent_id) searchParams.set("agent_id", params.agent_id);
  if (params?.action_type) searchParams.set("action_type", params.action_type);
  const qs = searchParams.toString();
  return api<ActionLog[]>(
    `/api/v1/workspaces/${slug}/actions${qs ? `?${qs}` : ""}`,
  );
}

export async function getReplay(slug: string): Promise<{
  workspace_slug: string;
  from_time: string | null;
  to_time: string | null;
  events: ReplayEvent[];
}> {
  return api(`/api/v1/workspaces/${slug}/replay`);
}

export async function getRollbackManifest(slug: string): Promise<RollbackManifest> {
  return api<RollbackManifest>(`/api/v1/workspaces/${slug}/rollback-manifest`);
}

export async function getRollbackPlan(
  slug: string,
  actionId: string,
): Promise<RollbackPlan> {
  return api<RollbackPlan>(
    `/api/v1/workspaces/${slug}/actions/${actionId}/rollback-plan`,
  );
}

export async function getExport(slug: string): Promise<{
  workspace_slug: string;
  exported_at: string;
  action_count: number;
  actions: ActionLog[];
}> {
  return api(`/api/v1/workspaces/${slug}/actions/export`);
}

export async function getSOC2Preview(slug: string) {
  return api<Record<string, unknown>>(
    `/api/v1/workspaces/${slug}/reports/soc2/preview`,
  );
}

export function getSOC2DownloadURL(slug: string): string {
  return `${API_URL}/api/v1/workspaces/${slug}/reports/soc2`;
}

// ── Chart Data ──────────────────────────────────────────────────────────

export interface DailyCount {
  date: string;
  count: number;
}

export interface ActionTypeCount {
  action_type: string;
  count: number;
}

export interface AgentCount {
  agent_id: string;
  count: number;
}

export interface ChartData {
  daily_activity: DailyCount[];
  action_types: ActionTypeCount[];
  agents: AgentCount[];
}

export async function getChartData(
  slug: string,
  days = 7,
): Promise<ChartData> {
  return api<ChartData>(
    `/api/v1/workspaces/${slug}/chart-data?days=${days}`,
  );
}

export async function bootstrapDemoData(): Promise<{
  workspace_slug: string;
  workspace_created: boolean;
  seeded: boolean;
  action_count: number;
}> {
  return api(`/api/v1/demo/bootstrap`, {
    method: "POST",
  });
}

export async function getWorkspaceApiKeys(
  slug: string,
): Promise<WorkspaceApiKey[]> {
  return api<WorkspaceApiKey[]>(`/api/v1/workspaces/${slug}/api-keys`);
}

export async function requestApproval(
  slug: string,
  actionId: string,
): Promise<{ action_id: string; status: string; message: string }> {
  return api(`/api/v1/workspaces/${slug}/actions/${actionId}/request-approval`, {
    method: "POST",
  });
}
