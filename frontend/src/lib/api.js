import { supabase } from "./supabase";

export const API =
  import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export async function apiFetch(path, options = {}) {
  const {
    headers: customHeaders = {},
    ...requestOptions
  } = options;

  const { data, error: sessionError } = await supabase.auth.getSession();

  if (sessionError) {
    throw new Error(sessionError.message);
  }

  const token = data?.session?.access_token;

  const headers = new Headers(customHeaders);

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const isFormData = requestOptions.body instanceof FormData;

  if (!isFormData && requestOptions.body !== undefined) {
    headers.set("Content-Type", "application/json");
  }

  let response;

  try {
    response = await fetch(`${API}${path}`, {
      ...requestOptions,
      headers,
    });
  } catch {
    throw new Error(
      "Cannot connect to the ClaimPilot backend. Check that FastAPI is running on port 8000."
    );
  }

  const contentType = response.headers.get("content-type") || "";

  let result;

  if (contentType.includes("application/json")) {
    result = await response.json();
  } else {
    result = await response.text();
  }

  if (!response.ok) {
    const message =
      typeof result === "object" && result !== null
        ? result.detail || result.message || result.error
        : result;

    if (response.status === 401) {
      throw new Error(
        "Your session is invalid or expired. Please sign in again."
      );
    }

    if (response.status === 403) {
      throw new Error(
        "You do not have permission to perform this operation."
      );
    }

    throw new Error(
      message || `Request failed with status ${response.status}.`
    );
  }

  return result;
}