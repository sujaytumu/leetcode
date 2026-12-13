"use client";

import { useEffect, useRef, useState } from "react";
import Confetti from "./Confetti";
import { toast } from "@/lib/toast";

interface Topic { key: string; label: string; solved: number; total: number }

/**
 * Celebrates the moment you finish a whole topic: confetti and a toast. It only reacts to a topic that goes from unfinished to
 * finished while you are on the page, never to topics that were already complete when the sheet loaded or when you switch sheets.
 */
export default function TopicCelebration({ scope, topics }: { scope: string; topics: Topic[] }) {
  const [burst, setBurst] = useState(0);
  const before = useRef<{ scope: string; done: Map<string, { solved: number; total: number }> } | null>(null);
  const signature = topics.map((t) => `${t.key}:${t.solved}/${t.total}`).join("|");

  useEffect(() => {
    const now = new Map(topics.map((t) => [t.key, { solved: t.solved, total: t.total }]));
    const prev = before.current;
    before.current = { scope, done: now };
    if (!prev || prev.scope !== scope) return;                      // first look at this sheet: just remember it
    for (const t of topics) {
      const was = prev.done.get(t.key);
      if (was && was.total === t.total && was.solved < t.total && t.solved === t.total && t.total > 0) {
        toast(`${t.label} complete 🎉`);
        setBurst((n) => n + 1);
        break;                                                      // one celebration per change is plenty
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scope, signature]);

  return <Confetti burst={burst} />;
}
