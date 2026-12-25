import { failureMessage, isClientId } from "./apierr";
import { authHeaders, authToken, expireSession } from "./auth";
import { loading } from "./loading";

/** Same-origin: next.config.mjs rewrites /api/* to the backend, so there is no CORS and no preflight. */
export const API = "";

export type Difficulty = "EASY" | "MEDIUM" | "HARD";
export type Status = "TODO" | "ATTEMPTED" | "SOLVED";
/** Language key as served by GET /api/meta (e.g. "java", "cpp"); the set is owned by the backend. */
export type Lang = string;

export interface ProblemSummary {
  id: number; slug: string; title: string; difficulty: Difficulty;
  tags: string[]; status: Status; bookmarked: boolean;
  /** Percent of all submissions that were accepted; null/absent until someone submits. */
  acceptance?: number | null;
  /** Position in the study path; shown as the problem's number. Falls back to id for older servers. */
  number?: number | null;
}
export interface ProblemDetail extends ProblemSummary {
  description: string; starterCode: Record<string, string>;
  samples: { input: string; expectedOutput: string }[];
}
export interface Page<T> { items: T[]; page: number; size: number; totalElements: number; totalPages: number }
export interface CaseResult {
  index: number; sample: boolean; passed: boolean; verdict: string;
  input: string | null; expected: string | null; actual: string | null; error: string | null; timeMs: number | null;
  /** What the user's own code printed (debug output); absent on older servers. */
  stdout?: string | null;
}
export interface RunResponse {
  verdict: string; passed: number; total: number; runtimeMs: number | null; memoryKb?: number | null;
  message: string | null; cases: CaseResult[]; submissionId: number | null;
}
export interface Submission {
  id: number; language: Lang; verdict: string; passed: number; total: number;
  runtimeMs: number | null; memoryKb?: number | null; createdAt: string; code: string;
}
export interface Bin { from: number; to: number; count: number }
/** How one measurement compares with other accepted submissions in the same language. */
export interface Distribution { value: number; beatsPercent: number | null; userBin: number; bins: Bin[] }
export interface SubmissionStats {
  submissionId: number; language: Lang; sampleSize: number; runtime: Distribution | null; memory: Distribution | null;
}
export interface Progress {
  total: number; solved: number; attempted: number; bookmarked: number;
  byDifficulty: Record<string, { total: number; solved: number }>;
}
export interface MetaOption { key: string; label: string }
export interface LanguageOption { key: string; label: string; editorMode: string }
export interface Meta {
  difficulties: MetaOption[]; statuses: MetaOption[]; languages: LanguageOption[];
  defaultLanguage: string; pageSize: number;
}
export interface DailyDay { date: string; problem: ProblemSummary; solved: boolean }
export interface DailyCalendar { month: string; total: number; solved: number; days: DailyDay[] }
export interface Recommendation { problem: ProblemSummary; reason: string }
export interface Recommendations { next: Recommendation[]; unfinished: Recommendation[]; revisit: Recommendation[] }
export interface Topic { tag: string; total: number; solved: number; byDifficulty: Record<string, number> }
/** "hash-table" -> "Hash Table" */
const ACRONYMS = new Set(["bfs", "dfs", "bst", "dp", "lru", "api", "sql", "gcd", "lcm", "kmp", "avl", "dag", "mst", "sde", "a2z"]);
export const tagLabel = (tag: string): string => tag.split("-").map((w) => (ACRONYMS.has(w) ? w.toUpperCase() : w.charAt(0).toUpperCase() + w.slice(1))).join(" ");
export interface DayCount { date: string; count: number }
export interface RecentSolve { slug: string; title: string; difficulty: Difficulty; language: string; at: string }
export interface ProfileInfo {
  displayName: string; username: string; headline: string; company: string; location: string;
  school: string; website: string; github: string; linkedin: string; tags: string[];
  /** Version of the uploaded photo (empty / absent when none). */
  photo?: string;
}
export interface Badge {
  id: string; title: string; description: string; category: string; target: number; progress: number; earned: boolean;
}
export interface CommunityStats {
  /** Absent on servers older than the public-profiles release. */
  views?: number; viewsLastWeek?: number;
  /** Absent on servers older than the solutions release. */
  solutions?: number; solutionsLastWeek?: number;
  discuss: number; discussLastWeek: number; reputation: number; reputationLastWeek: number;
}
export interface Profile {
  /** Absent on servers older than the community-stats release. */
  community?: CommunityStats;
  social?: { followers: number; following: number };
  progress: Progress; attempting: number; submissionsPastYear: number; activeDays: number;
  maxStreak: number; currentStreak: number; calendar: DayCount[]; recentAccepted: RecentSolve[];
  skills: { tag: string; solved: number }[]; languages: { language: string; solved: number }[];
  badges: Badge[];
}
export interface Study { hints: string[]; approach: string; time: string; space: string }
export interface Plan {
  id: string; title: string; blurb: string; total: number; solved: number; problems: ProblemSummary[];
}
export interface Daily { date: string; problem: ProblemSummary }
export interface Answer { editorial: string | null; solutions: Record<string, string>; bruteForce?: Record<string, string> | null }
export interface ExecutionStatus { enabled: boolean; reachable: boolean; provider: string; message: string }

export class ApiError extends Error {
  /** Milliseconds the server asked us to wait (Retry-After) before trying again, when it said so. */
  retryAfterMs?: number;
  constructor(message: string, public status: number, public transient: boolean) { super(message); }
}

export function clientId(): string {
  let id = localStorage.getItem("lc-client-id");
  // A stored id that is not a UUID is rejected with HTTP 400 on every call, so replace it.
  if (!isClientId(id)) { id = crypto.randomUUID(); localStorage.setItem("lc-client-id", id); }
  return id;
}

/** Every failure becomes an ApiError with a message that can be shown to the user as-is. */
export async function api<T>(path: string, init: RequestInit = {}, timeoutMs = 30000): Promise<T> {
  const tracked = !init.method || init.method === "GET";
  if (tracked) loading.start();
  try {
    // A reading that gets "too many requests" (a busy or free-tier host) is tried again a few times, a little later,
    // instead of failing the whole page. Only GETs: repeating a POST could do the thing twice.
    for (let attempt = 0; ; attempt++) {
      try { return await request<T>(path, init, timeoutMs); } catch (e) {
        if (!(tracked && e instanceof ApiError && e.status === 429 && attempt < 3)) throw e;
        await new Promise((r) => setTimeout(r, Math.min(e.retryAfterMs ?? 1500 * (attempt + 1), 10000)));
      }
    }
  } finally { if (tracked) loading.end(); }
}

async function request<T>(path: string, init: RequestInit, timeoutMs: number): Promise<T> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  let res: Response;
  try {
    res = await fetch(`${API}${path}`, {
      ...init,
      signal: ctrl.signal,
      headers: { "Content-Type": "application/json", "X-Client-Id": clientId(), ...authHeaders(), ...(init.headers ?? {}) },
    });
  } catch (e) {
    const aborted = (e as Error).name === "AbortError";
    throw new ApiError(
      aborted
        ? "The server is slow to respond. Give it a moment and try again."
        : "Can't reach the server. It may be restarting, so check your connection and try again in a minute.",
      0, true);
  } finally {
    clearTimeout(timer);
  }
  if (!res.ok) {
    // Stay signed in until an explicit log out: only drop the login when the server itself confirms the token is rejected.
    if (res.status === 401 && authToken() && await tokenRejected()) expireSession();
    let msg = "";
    try { const j = await res.json(); msg = j.detail || j.message || j.title || ""; } catch {}
    const transient = res.status === 429 || res.status === 502 || res.status === 503 || res.status === 504;
    const err = new ApiError(failureMessage(res.status, msg, path), res.status, transient);
    const wait = Number(res.headers.get("retry-after"));
    if (res.status === 429 && wait > 0) err.retryAfterMs = wait * 1000;
    throw err;
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

/** Retries transient failures (cold start) so a sleeping free-tier server recovers without the user doing anything. */
export async function apiWithWake<T>(
  path: string, onWaiting: (attempt: number) => void, tries = 30, delayMs = 6000,
): Promise<T> {
  loading.start(); // stays "loading" across silent retries while a sleeping server wakes up
  try {
    for (let attempt = 1; ; attempt++) {
      try { return await api<T>(path, {}, 20000); }
      catch (e) {
        if (!(e instanceof ApiError) || !e.transient || attempt >= tries) throw e;
        onWaiting(attempt);
        await new Promise((r) => setTimeout(r, delayMs));
      }
    }
  } finally { loading.end(); }
}

/** Every problem, following pagination (the server caps page size at 100). */
export async function fetchAllProblems(): Promise<ProblemSummary[]> {
  const first = await api<Page<ProblemSummary>>(`/api/problems?page=0&size=100`, {}, 20000);
  // The remaining pages are independent, so fetch them side by side instead of one after another.
  const rest = await Promise.all(Array.from({ length: Math.max(0, first.totalPages - 1) }, (_, i) =>
    api<Page<ProblemSummary>>(`/api/problems?page=${i + 1}&size=100`, {}, 20000)));
  return [...first.items, ...rest.flatMap((d) => d.items)];
}

/** The browser's own calendar day as YYYY-MM-DD, so the server picks the daily problem for the user's local date. */
export function localDate(d = new Date()): string {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

/** IANA time zone of the browser (e.g. Asia/Kolkata) so the server rolls days over at the user's midnight. */
export function localZone(): string {
  try { return Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC"; } catch { return "UTC"; }
}
export interface PublicProfile { info: ProfileInfo; profile: Profile; rank: number | null; youFollow: boolean; you: boolean }
export const publicProfilePath = (username: string) => `/api/users/${encodeURIComponent(username)}?zone=${encodeURIComponent(localZone())}`;
export const profilePath = () => `/api/profile?zone=${encodeURIComponent(localZone())}`;

/** True only if /api/auth/me also answers 401 for the saved token; a network error or a one-off 401 keeps the login. */
async function tokenRejected(): Promise<boolean> {
  try {
    const r = await fetch(`${API}/api/auth/me`, { headers: { "X-Client-Id": clientId(), ...authHeaders() } });
    return r.status === 401;
  } catch { return false; }
}
