/** Rough practice time per problem, in minutes, by difficulty (a planning aid, not a promise). */
const MINUTES = { EASY: 20, MEDIUM: 40, HARD: 75 } as const;

/** Minutes of practice left for the problems that are not done yet. */
export function minutesLeft(left: { EASY: number; MEDIUM: number; HARD: number }): number {
  return left.EASY * MINUTES.EASY + left.MEDIUM * MINUTES.MEDIUM + left.HARD * MINUTES.HARD;
}

/** "about 42 h" / "about 3 h 20 min" / "about 35 min"; empty when nothing is left. */
export function fmtLeft(minutes: number): string {
  if (minutes <= 0) return "";
  if (minutes < 60) return `about ${Math.round(minutes / 5) * 5 || 5} min`;
  const h = Math.floor(minutes / 60), m = Math.round((minutes % 60) / 5) * 5;
  if (h >= 10 || m === 0 || m === 60) return `about ${h + (m === 60 ? 1 : 0)} h`;
  return `about ${h} h ${m} min`;
}

export type StatusFilter = "" | "todo" | "done" | "revise";

/** Whether a problem passes the status filter. */
export function passesStatus(filter: StatusFilter, done: boolean, marked: boolean): boolean {
  return filter === "" || (filter === "todo" && !done) || (filter === "done" && done) || (filter === "revise" && marked);
}
