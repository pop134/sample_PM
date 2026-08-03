// Auth API functions (WBS 1.6 / 1.2.3 client side).

import { ApiError } from "@/api/client";
import type { Token, User } from "@/api/types";

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

/** Log in via the OAuth2 password flow (form-encoded, per the backend). */
export async function login(email: string, password: string): Promise<Token> {
  const body = new URLSearchParams({ username: email, password });
  const resp = await fetch(`${BASE_URL}/api/auth/token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body,
  });
  if (!resp.ok) {
    const detail = await resp.json().catch(() => ({ detail: resp.statusText }));
    throw new ApiError(resp.status, detail.detail ?? "Login failed");
  }
  return (await resp.json()) as Token;
}

export async function register(email: string, password: string): Promise<User> {
  const resp = await fetch(`${BASE_URL}/api/auth/register`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!resp.ok) {
    const detail = await resp.json().catch(() => ({ detail: resp.statusText }));
    throw new ApiError(resp.status, detail.detail ?? "Registration failed");
  }
  return (await resp.json()) as User;
}
