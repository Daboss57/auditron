const API_URL = process.env.LEDGER_API_URL || "http://localhost:8000";
const API_KEY = process.env.LEDGER_API_KEY || "local-dev-key";

export async function ledgerAdminFetch(
  path: string,
  init: RequestInit = {},
) {
  return fetch(`${API_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "x-api-key": API_KEY,
      ...init.headers,
    },
    cache: "no-store",
  });
}