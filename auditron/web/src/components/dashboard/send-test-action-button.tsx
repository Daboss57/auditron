"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { FlaskConical } from "lucide-react";
import { Button } from "@/components/ui/button";

export function SendTestActionButton({
  workspaceSlug,
}: {
  workspaceSlug: string;
}) {
  const router = useRouter();
  const [message, setMessage] = useState<string | null>(null);
  const [isPending, startTransition] = useTransition();

  async function handleClick() {
    setMessage(null);
    const response = await fetch("/api/onboarding/test-action", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ workspaceSlug }),
    });
    const payload = (await response.json()) as { message?: string };
    setMessage(payload.message ?? (response.ok ? "Test action sent." : "Request failed."));
    if (response.ok) {
      startTransition(() => {
        router.refresh();
      });
    }
  }

  return (
    <div className="flex flex-wrap items-center gap-3">
      <Button className="gap-2" disabled={isPending} onClick={() => void handleClick()}>
        <FlaskConical className="h-4 w-4" />
        {isPending ? "Sending..." : "Send Test Action"}
      </Button>
      {message ? <p className="text-sm text-muted-foreground">{message}</p> : null}
    </div>
  );
}