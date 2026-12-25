/** Small pure helpers for API failures (kept import-free so they are easy to unit-test). */

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

/** The server requires X-Client-Id to be a UUID; anything else is answered with HTTP 400 on every call. */
export const isClientId = (v: string | null | undefined): v is string => !!v && UUID.test(v);

/** The text shown for a failed request. A 400 names the endpoint so a rejected request can be traced at a glance. */
export function failureMessage(status: number, detail: string, path: string): string {
  const transient = status === 502 || status === 503 || status === 504;
  if (!detail && status === 429) detail = "Too many requests right now. Wait a few seconds and try again.";
  if (!detail) detail = transient ? "The server is starting up." : status === 400 ? "The server rejected the request." : status >= 500 ? `Something went wrong on the server (HTTP ${status}). Try again in a moment.` : `Request failed (HTTP ${status}).`;
  // Sign-in, sign-up and reset messages are written for the person on the page; no endpoint suffix there.
  if (status === 400 && !path.startsWith("/api/auth/")) return `${detail.replace(/\.$/, "")} (HTTP 400 on ${path.split("?")[0]})`;
  return detail;
}
