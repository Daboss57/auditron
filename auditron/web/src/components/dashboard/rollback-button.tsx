"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { RotateCcw } from "lucide-react";
import { Button } from "@/components/ui/button";

export function RollbackButton({
  workspaceSlug,
  actionId,
}: {
  workspaceSlug: string;
  actionId: string;
}) {
  const router = useRouter();
  const [isPending, startTransition] = useTransition();
  const [message, setMessage] = useState<string | null>(null);

  async function handleClick() {
    setMessage(null);
    const response = await fetch("/api/remediation/rollback", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        workspaceSlug,
        actionId,
        rationale: "Triggered from dashboard remediation flow",
      }),
    });
    const payload = (await response.json()) as { message?: string; detail?: string };
    setMessage(payload.message ?? payload.detail ?? "Rollback request failed.");
    if (response.ok) {
      startTransition(() => {
        router.refresh();
      });
    }
  }

  return (
    <div className="space-y-2">
      <Button className="gap-2" onClick={() => void handleClick()} disabled={isPending}>
        <RotateCcw className="h-4 w-4" />
        {isPending ? "Processing..." : "Run Rollback Stub"}
      </Button>
      {message ? <p className="text-sm text-muted-foreground">{message}</p> : null}
    </div>
  );
}