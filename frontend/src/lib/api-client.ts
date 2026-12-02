const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api/v1";

export class ApiError extends Error {
  status: number;
  detail: unknown;

  constructor(status: number, message: string, detail?: unknown) {
    super(message);
    this.status = status;
    this.detail = detail;
  }
}

export function getStoredToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("aiforge_access_token");
}

export function setStoredSession(accessToken: string, refreshToken: string): void {
  localStorage.setItem("aiforge_access_token", accessToken);
  localStorage.setItem("aiforge_refresh_token", refreshToken);
}

export function clearStoredSession(): void {
  localStorage.removeItem("aiforge_access_token");
  localStorage.removeItem("aiforge_refresh_token");
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit & { idempotencyKey?: string } = {},
): Promise<T> {
  const token = getStoredToken();
  const headers = new Headers(options.headers);
  if (!headers.has("Content-Type") && options.body) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  if (options.idempotencyKey) {
    headers.set("Idempotency-Key", options.idempotencyKey);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let payload: Record<string, unknown> = {};
    try {
      payload = (await response.json()) as Record<string, unknown>;
    } catch {
      payload = { detail: response.statusText };
    }
    const msg =
      response.status === 409
        ? "Version conflict: another user or agent modified this item. Please refresh and retry."
        : String(payload.detail ?? payload.message ?? response.statusText);
    throw new ApiError(response.status, msg, payload);
  }

  return (await response.json()) as T;
}

export function subscribeToOrgEvents(onInvalidate: () => void): () => void {
  if (typeof window === "undefined") return () => {};
  const source = new EventSource(`${API_BASE}/events/stream`);
  source.addEventListener("invalidation", () => onInvalidate());
  return () => source.close();
}
