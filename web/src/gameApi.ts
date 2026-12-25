export type DatabaseCheck =
  | { status: "connected" }
  | { status: "disconnected"; help: string }
  | { status: "server-down" };

export async function checkDatabase(): Promise<DatabaseCheck> {
  try {
    const response = await fetch("/api/health");
    if (response.ok) return { status: "connected" };
    if (response.status === 503) {
      const { detail } = (await response.json()) as { detail: string };
      return { status: "disconnected", help: detail };
    }
  } catch {
    return { status: "server-down" };
  }
  return { status: "server-down" };
}
