export type ToastKind = "ok" | "info" | "warn";

/** Show a short message at the bottom of the screen. Safe to call from anywhere on the client; does nothing on the server. */
export function toast(message: string, kind: ToastKind = "ok"): void {
  if (typeof window === "undefined") return;
  window.dispatchEvent(new CustomEvent("lc-toast", { detail: { message, kind } }));
}
