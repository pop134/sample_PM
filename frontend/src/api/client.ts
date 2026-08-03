// Centralised, typed HTTP client (WBS 1.5.1).
//
// All requests flow through `request`, which attaches the base URL and auth
// token, and maps failures into a single `ApiError` type the UI can branch on.
// Response shapes live in `types.ts`, kept aligned with the backend OpenAPI
// contract (regenerate with `scripts/export_openapi.py` + openapi-typescript).

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";
const TOKEN_KEY = "weather-dashboard-token";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public code: string = "error",
  ) {
    super(message);
    this.name = "ApiError";
  }

  get isNotFound(): boolean {
    return this.status === 404;
  }

  get isAuth(): boolean {
    return this.status === 401 || this.status === 403;
  }
}

export function setAuthToken(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export function getAuthToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

function buildUrl(path: string, params?: Record<string, unknown>): string {
  const url = new URL(`${BASE_URL}/api${path}`, window.location.origin);
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== undefined && value !== null) {
        url.searchParams.set(key, String(value));
      }
    }
  }
  return url.toString();
}

interface RequestOptions {
  method?: string;
  params?: Record<string, unknown>;
  body?: unknown;
}

export async function request<T>(
  path: string,
  { method = "GET", params, body }: RequestOptions = {},
): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  const token = getAuthToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";

  let resp: Response;
  try {
    resp = await fetch(buildUrl(path, params), {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    // Network failure — no HTTP status available.
    throw new ApiError(0, "Network error — is the API reachable?", "network");
  }

  if (!resp.ok) {
    let detail = resp.statusText;
    let code = "error";
    try {
      const errBody = await resp.json();
      detail = errBody.detail ?? detail;
      code = errBody.code ?? code;
    } catch {
      // no JSON error body
    }
    throw new ApiError(resp.status, detail, code);
  }

  if (resp.status === 204) return undefined as T;
  return (await resp.json()) as T;
}

export function apiGet<T>(
  path: string,
  params?: Record<string, unknown>,
): Promise<T> {
  return request<T>(path, { params });
}
