"use client";
import Link from "next/link";
import CountUp from "./CountUp";
import { useEffect, useRef, useState } from "react";
import { api, localDate, profilePath } from "@/lib/api";
import { toast } from "@/lib/toast";

const KEY = "lc-streak";
interface Cached { n: number; today: boolean; day: string; at: number }
interface View { n: number | null; today: boolean }

/**
 * LeetCode's flame + number in the top bar: your current daily streak, linking to the daily challenge.
 * The flame is lit while you have already solved something today and grey until then (with a hint to keep the streak alive);
 * solving a problem lights it up on the spot.
 */
export default function StreakChip() {
  const [view, setView] = useState<View>({ n: null, today: false });
  const [ignite, setIgnite] = useState(0);
  const latest = useRef(view);
  latest.current = view;

  useEffect(() => {
    const day = localDate();
    const save = (n: number, today: boolean) => {
      try { sessionStorage.setItem(KEY, JSON.stringify({ n, today, day, at: Date.now() } satisfies Cached)); } catch { /* storage blocked */ }
    };
    // The full profile is a heavy request, so reuse a value fetched in the last few minutes (and on the same calendar day).
    let fresh = false;
    try {
      const c = JSON.parse(sessionStorage.getItem(KEY) ?? "null") as Cached | null;
      if (c && c.day === day) { setView({ n: c.n, today: c.today }); fresh = Date.now() - c.at < 5 * 60_000; }
      else if (c) setView({ n: c.n, today: false });
    } catch { /* storage blocked */ }
    if (!fresh) {
      api<{ currentStreak?: number; calendar?: { date: string; count: number }[] }>(profilePath()).then((p) => {
        const n = p.currentStreak ?? 0;
        const today = (p.calendar ?? []).some((d) => d.date === day && d.count > 0);
        setView({ n, today });
        save(n, today);
      }).catch(() => setView((cur) => ({ n: cur.n ?? 0, today: cur.today })));
    }
    // A problem was just solved on this page: light the flame, and count the day if it was the first solve today.
    const onSolved = () => {
      const cur = latest.current;
      const n = cur.today ? (cur.n ?? 0) : (cur.n ?? 0) + 1;
      setView({ n, today: true });
      save(n, true);
      if (!cur.today) { toast(`${n}-day streak 🔥`, "info"); setIgnite((k) => k + 1); }
    };
    window.addEventListener("lc-solved", onSolved);
    return () => window.removeEventListener("lc-solved", onSolved);
  }, []);

  const count = view.n ?? 0;
  const today = view.today;
  const title = today ? `Streak: ${count} day${count === 1 ? "" : "s"}. You have solved a problem today.`
    : count > 0 ? `Solve one problem today to keep your ${count}-day streak alive.` : "Solve a problem today to start a streak.";
  return (
    <Link href="/daily" key={ignite} className={`streakchip ${today ? "lit" : "cold"}${ignite ? " ignite" : ""}`} title={title} aria-label={`Daily challenge streak: ${count}. ${title}`}>
      <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <path d="M12 3c.5 3-1.5 4.5-3 6.5C7.5 11.5 7 13 7 14.5a5 5 0 0 0 10 0c0-2-1-3.3-2-4.5-.3 1.2-1 2-2 2 .8-2.5.5-6-1-9Z" />
      </svg>
      <span><CountUp value={count} /></span>
    </Link>
  );
}
