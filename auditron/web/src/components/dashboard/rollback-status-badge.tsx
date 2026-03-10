import { Badge } from "@/components/ui/badge";
import type { RollbackManifestEntry } from "@/lib/api";

export function RollbackStatusBadge({
  status,
}: {
  status: RollbackManifestEntry["rollback_status"];
}) {
  if (status === "executed") {
    return <Badge variant="success">executed</Badge>;
  }
  if (status === "approval_pending") {
    return <Badge variant="warning">approval pending</Badge>;
  }
  if (status === "approval_required") {
    return <Badge variant="warning">approval required</Badge>;
  }
  if (status === "denied") {
    return <Badge variant="destructive">denied</Badge>;
  }
  if (status === "available") {
    return <Badge variant="info">available</Badge>;
  }
  return <Badge variant="outline">not supported</Badge>;
}