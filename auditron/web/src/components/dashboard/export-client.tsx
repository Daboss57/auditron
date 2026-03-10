"use client";

import { useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Download, FileJson, FileText } from "lucide-react";

export function ExportClient({ initialWorkspace }: { initialWorkspace: string }) {
  const [workspace, setWorkspace] = useState(initialWorkspace);

  const apiBase =
    typeof window !== "undefined"
      ? `${window.location.origin}/api/export`
      : "/api/export";

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold">Export</h2>
        <p className="text-muted-foreground">
          Download audit data and compliance reports.
        </p>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>Workspace</CardTitle>
        </CardHeader>
        <CardContent>
          <Input
            value={workspace}
            onChange={(e) => setWorkspace(e.target.value)}
            placeholder="workspace-slug"
            className="max-w-xs"
          />
        </CardContent>
      </Card>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <Card className="flex flex-col">
          <CardHeader className="flex flex-row items-center gap-3">
            <FileJson className="h-5 w-5 text-primary" />
            <div>
              <CardTitle>Actions JSON</CardTitle>
              <p className="text-sm text-muted-foreground">Full action log in JSON format.</p>
            </div>
          </CardHeader>
          <CardContent className="mt-auto">
            <a href={`${apiBase}/actions/${encodeURIComponent(workspace)}`} target="_blank" rel="noopener noreferrer">
              <Button variant="outline" className="w-full gap-2">
                <Download className="h-4 w-4" />
                Download JSON
              </Button>
            </a>
          </CardContent>
        </Card>

        <Card className="flex flex-col">
          <CardHeader className="flex flex-row items-center gap-3">
            <FileText className="h-5 w-5 text-primary" />
            <div>
              <CardTitle>SOC 2 Preview</CardTitle>
              <p className="text-sm text-muted-foreground">Evidence mapping preview (JSON).</p>
            </div>
          </CardHeader>
          <CardContent className="mt-auto">
            <a href={`${apiBase}/soc2-preview/${encodeURIComponent(workspace)}`} target="_blank" rel="noopener noreferrer">
              <Button variant="outline" className="w-full gap-2">
                <Download className="h-4 w-4" />
                Preview Report
              </Button>
            </a>
          </CardContent>
        </Card>

        <Card className="flex flex-col">
          <CardHeader className="flex flex-row items-center gap-3">
            <FileText className="h-5 w-5 text-emerald-500" />
            <div>
              <CardTitle>
                SOC 2 PDF <Badge variant="success" className="ml-2">New</Badge>
              </CardTitle>
              <p className="text-sm text-muted-foreground">Full signed compliance report.</p>
            </div>
          </CardHeader>
          <CardContent className="mt-auto">
            <a href={`${apiBase}/soc2-report/${encodeURIComponent(workspace)}`} target="_blank" rel="noopener noreferrer">
              <Button className="w-full gap-2">
                <Download className="h-4 w-4" />
                Generate PDF
              </Button>
            </a>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}