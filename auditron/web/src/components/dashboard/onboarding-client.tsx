"use client";

import { useMemo, useState, useTransition } from "react";
import { useRouter } from "next/navigation";
import type { Workspace, WorkspaceApiKey } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { SendTestActionButton } from "@/components/dashboard/send-test-action-button";

type IntegrationMode = "python" | "typescript" | "webhook";

export function OnboardingClient({
  currentWorkspaceSlug,
  workspaces,
  apiKeys,
}: {
  currentWorkspaceSlug: string;
  workspaces: Workspace[];
  apiKeys: WorkspaceApiKey[];
}) {
  const router = useRouter();
  const [isPending, startTransition] = useTransition();
  const [mode, setMode] = useState<IntegrationMode>("python");
  const [latestKey, setLatestKey] = useState<string | null>(null);
  const [status, setStatus] = useState<string | null>(null);
  const [workspaceForm, setWorkspaceForm] = useState({ slug: "", displayName: "" });
  const [keyName, setKeyName] = useState("Production ingest key");

  const displayKey = latestKey ?? "<paste-generated-key>";
  const snippets = useMemo(() => ({
    python: `from ledger_sdk import LedgerClient\n\nclient = LedgerClient(\n    base_url="http://localhost:8000",\n    api_key="${displayKey}",\n    workspace_slug="${currentWorkspaceSlug}",\n)\n\nclient.log_action(\n    agent_id="support-agent",\n    action_type="email.send",\n    context={"recipient": "user@example.com"},\n    output={"status": "queued"},\n)`,
    typescript: `await fetch("http://localhost:8000/api/v1/ingest", {\n  method: "POST",\n  headers: {\n    "Content-Type": "application/json",\n    "x-api-key": "${displayKey}",\n  },\n  body: JSON.stringify({\n    workspace_slug: "${currentWorkspaceSlug}",\n    action: {\n      agent_id: "support-agent",\n      action_type: "email.send",\n      context: { recipient: "user@example.com" },\n      output: { status: "queued" },\n      metadata: { source: "web-app" },\n    },\n  }),\n});`,
    webhook: `POST /api/v1/webhooks/actions\n\nHeaders:\n  Content-Type: application/json\n  x-api-key: ${displayKey}\n\nBody:\n{\n  "workspace_slug": "${currentWorkspaceSlug}",\n  "action": {\n    "agent_id": "billing-agent",\n    "action_type": "payment.refund",\n    "context": { "amount": 49.99 },\n    "output": { "status": "approved" },\n    "metadata": { "source": "zapier" }\n  }\n}`,
  }), [displayKey, currentWorkspaceSlug]);

  async function createWorkspace() {
    setStatus(null);
    const response = await fetch("/api/onboarding/workspaces", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(workspaceForm),
    });
    const payload = (await response.json()) as { slug?: string; detail?: string };
    setStatus(response.ok ? `Workspace ${payload.slug ?? workspaceForm.slug} created.` : payload.detail ?? "Failed to create workspace.");
    if (response.ok) {
      setWorkspaceForm({ slug: "", displayName: "" });
      startTransition(() => router.refresh());
    }
  }

  async function createKey() {
    setStatus(null);
    const response = await fetch("/api/onboarding/api-keys", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ workspaceSlug: currentWorkspaceSlug, name: keyName }),
    });
    const payload = (await response.json()) as { api_key?: string; detail?: string };
    setStatus(response.ok ? "New API key created." : payload.detail ?? "Failed to create key.");
    if (response.ok) {
      setLatestKey(payload.api_key ?? null);
      startTransition(() => router.refresh());
    }
  }

  async function revokeKey(keyId: string) {
    setStatus(null);
    const response = await fetch(`/api/onboarding/api-keys/${keyId}/revoke`, { method: "POST" });
    const payload = (await response.json()) as { detail?: string };
    setStatus(response.ok ? "API key revoked." : payload.detail ?? "Failed to revoke key.");
    if (response.ok) {
      startTransition(() => router.refresh());
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Onboarding</h2>
        <p className="text-muted-foreground">Create a workspace, issue an ingest key, integrate, and verify the first action.</p>
      </div>

      {status ? <p className="text-sm text-muted-foreground">{status}</p> : null}

      <div className="grid gap-6 xl:grid-cols-[1.05fr,0.95fr]">
        <Card>
          <CardHeader>
            <CardTitle>1. Create workspace</CardTitle>
            <CardDescription>Set up an isolated audit boundary for each customer or environment.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <Input placeholder="Workspace slug" value={workspaceForm.slug} onChange={(e) => setWorkspaceForm((current) => ({ ...current, slug: e.target.value }))} />
              <Input placeholder="Display name" value={workspaceForm.displayName} onChange={(e) => setWorkspaceForm((current) => ({ ...current, displayName: e.target.value }))} />
            </div>
            <Button disabled={isPending || !workspaceForm.slug || !workspaceForm.displayName} onClick={() => void createWorkspace()}>
              Create Workspace
            </Button>
            <div className="rounded-lg border border-border/60 bg-muted/20 p-4">
              <p className="mb-3 text-sm font-medium">Existing workspaces</p>
              <div className="flex flex-wrap gap-2">
                {workspaces.length === 0 ? <span className="text-sm text-muted-foreground">No workspaces yet.</span> : workspaces.map((workspace) => (
                  <Badge key={workspace.id} variant={workspace.slug === currentWorkspaceSlug ? "success" : "outline"}>
                    {workspace.display_name}
                  </Badge>
                ))}
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>2. API key management</CardTitle>
            <CardDescription>Generate a workspace-scoped ingest key and rotate it when needed.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex gap-3">
              <Input value={keyName} onChange={(e) => setKeyName(e.target.value)} />
              <Button disabled={isPending} onClick={() => void createKey()}>Generate Key</Button>
            </div>
            {latestKey ? (
              <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/5 p-4">
                <p className="mb-2 text-sm font-medium text-emerald-300">Copy this now. It will not be shown again.</p>
                <pre className="overflow-x-auto rounded-md bg-black/40 p-3 text-xs text-emerald-100">{latestKey}</pre>
              </div>
            ) : null}
            <div className="space-y-3">
              {apiKeys.length === 0 ? <p className="text-sm text-muted-foreground">No workspace-specific API keys yet.</p> : apiKeys.map((key) => (
                <div key={key.id} className="flex items-center justify-between rounded-lg border border-border/60 p-3">
                  <div>
                    <p className="text-sm font-medium">{key.name}</p>
                    <p className="text-xs text-muted-foreground">{key.key_prefix}... · created {new Date(key.created_at).toLocaleString()}</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge variant={key.is_active ? "success" : "outline"}>{key.is_active ? "active" : "revoked"}</Badge>
                    {key.is_active ? <Button variant="outline" size="sm" onClick={() => void revokeKey(key.id)}>Revoke</Button> : null}
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>3. Integration quickstart</CardTitle>
          <CardDescription>Use Python, TypeScript, or a webhook to send the first action in under 10 minutes.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {(["python", "typescript", "webhook"] as const).map((nextMode) => (
              <Button key={nextMode} variant={mode === nextMode ? "default" : "outline"} size="sm" onClick={() => setMode(nextMode)}>
                {nextMode === "typescript" ? "TypeScript" : nextMode.charAt(0).toUpperCase() + nextMode.slice(1)}
              </Button>
            ))}
          </div>
          <pre className="overflow-x-auto rounded-xl border border-border/60 bg-zinc-950 p-4 text-xs leading-6 text-zinc-100">{snippets[mode]}</pre>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>4. Verify ingestion</CardTitle>
          <CardDescription>Send a test event into {currentWorkspaceSlug} and then inspect it in Actions or Replay.</CardDescription>
        </CardHeader>
        <CardContent>
          <SendTestActionButton workspaceSlug={currentWorkspaceSlug} />
        </CardContent>
      </Card>
    </div>
  );
}