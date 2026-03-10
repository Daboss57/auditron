import { NextResponse } from "next/server";

const API_URL = process.env.LEDGER_API_URL || "http://localhost:8000";
const API_KEY = process.env.LEDGER_API_KEY || "local-dev-key";

export async function GET(
  _request: Request,
  context: { params: Promise<{ workspace: string }> },
) {
  const { workspace } = await context.params;
  const response = await fetch(
    `${API_URL}/api/v1/workspaces/${encodeURIComponent(workspace)}/reports/soc2`,
    {
      method: "POST",
      headers: {
        "x-api-key": API_KEY,
      },
      cache: "no-store",
    },
  );

  const body = await response.arrayBuffer();
  return new NextResponse(body, {
    status: response.status,
    headers: {
      "content-type": response.headers.get("content-type") || "application/pdf",
      "content-disposition":
        response.headers.get("content-disposition") ||
        `attachment; filename="soc2_report_${workspace}.pdf"`,
    },
  });
}