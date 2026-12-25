"use client";
import Link from "next/link";
import TopicCelebration from "@/components/TopicCelebration";
import CountUp from "@/components/CountUp";
import { useRouter } from "next/navigation";
import { memo, useCallback, useEffect, useState } from "react";
import { Page, ProblemSummary, tagLabel } from "@/lib/api";
import { prefetchProblem, swr } from "@/lib/local";
import FreeSpace from "@/components/FreeSpace";
import { SHEETS, Sheet, compareTopics, sheetFromParam, topicOf } from "@/lib/sheets";
import { fmtLeft, minutesLeft, passesStatus, type StatusFilter } from "@/lib/sheetStats";
import "../striver.css";

const SHEET_KEY = "lc-striver-sheet";
const TICK_KEY = "lc-striver-done";
const UNTICK_KEY = "lc-striver-undone";
const REVISE_KEY = "lc-striver-revise";
const OPEN_KEY = "lc-striver-open";
const ICON = {
  SOLVED: <span className="st-done" title="Solved" aria-label="Solved">✔</span>,
  ATTEMPTED: <span className="st-att" title="Attempted" aria-label="Attempted" />,
  TODO: null,
} as const;
const cap = (d: string) => d[0] + d.slice(1).toLowerCase();

const RING_COLOR = { EASY: "#00b8a3", MEDIUM: "#ffa116", HARD: "#ff375f" } as const;
/** Overall progress ring: one arc per difficulty (sized by how many problems it has), filled by how many you did. */
function Ring({ lvl, done, total }: { lvl: { l: "EASY" | "MEDIUM" | "HARD"; n: number; dn: number }[]; done: number; total: number }) {
  const R = 62, C = 2 * Math.PI * R;
  const segs = lvl.filter((x) => x.n > 0);
  const gap = segs.length > 1 ? 5 : 0, usable = C - gap * segs.length;
  let start = 0;
  const arcs = segs.map(({ l, n, dn }) => {
    const len = (usable * n) / total, fill = len * (dn / n), at = start;
    start += len + gap;
    return { l, len, fill, at };
  });
  const pct = total ? Math.round((done / total) * 100) : 0;
  return (
    <div className="sh-ring" role="img" aria-label={`${done} of ${total} done, ${pct} percent`}>
      <svg viewBox="0 0 150 150" width="100%" height="100%" aria-hidden="true">
        <g transform="rotate(-90 75 75)" fill="none" strokeWidth="11">
          {arcs.map((a) => <circle key={`t${a.l}`} cx="75" cy="75" r={R} stroke={RING_COLOR[a.l]} strokeOpacity=".2" strokeDasharray={`${a.len} ${C - a.len}`} strokeDashoffset={-a.at} />)}
          {arcs.filter((a) => a.fill > 0).map((a) => <circle key={`f${a.l}`} cx="75" cy="75" r={R} stroke={RING_COLOR[a.l]} strokeDasharray={`${a.fill} ${C - a.fill}`} strokeDashoffset={-a.at} className="sh-ring-fill" />)}
        </g>
      </svg>
      <div className="sh-ring-mid"><b><CountUp value={done} /></b><small>/ {total}</small><em>{pct}% done</em></div>
    </div>
  );
}

/** One row of the sheet. Memoised so ticking a problem re-renders that row only, not the whole sheet. */
const SheetRow = memo(function SheetRow({ p, d, done, mine, star, onToggle, onStar }: { p: ProblemSummary; d: string; done: boolean; mine: boolean; star: boolean; onToggle: (p: ProblemSummary) => void; onStar: (p: ProblemSummary) => void }) {
  const router = useRouter();
  const warm = (slug: string) => { prefetchProblem(slug); router.prefetch(`/problems/${slug}?lang=cpp`); };
  return (
    <li className={`sh-row ${d}`}>
                          <label className={`sh-check${p.status === "ATTEMPTED" && !done ? " att" : ""}`} title={done ? (p.status === "SOLVED" && !mine ? "Done from your solved history (tap to untick)" : "Marked done (tap to undo)") : "Mark as done"}>
                            <input type="checkbox" checked={done} onChange={() => onToggle(p)} aria-label={`Mark ${p.title} as done`} />
                            <i aria-hidden="true" />
                          </label>
                          <span className="sh-titlewrap">
                            <Link prefetch={false} className="sh-title" href={`/problems/${p.slug}?lang=cpp`} onPointerEnter={() => warm(p.slug)} onTouchStart={() => warm(p.slug)}>{p.number ?? p.id}. {p.title}</Link>
                            <button type="button" className={`sh-star${star ? " on" : ""}`} aria-pressed={star} onClick={() => onStar(p)} title={star ? "Remove from revision list" : "Mark for revision"} aria-label={star ? `Remove ${p.title} from revision list` : `Mark ${p.title} for revision`}>{star ? "★" : "☆"}</button>
                          </span>
                          <span className={`sh-diff ${p.difficulty}`}>{cap(p.difficulty)}</span>
                          <Link prefetch={false} href={`/problems/${p.slug}?lang=cpp`} className="sh-btn sh-solve" aria-label={`Solve ${p.title}`}>Solve</Link>
                          <Link prefetch={false} href={`/problems/${p.slug}?tab=solutions&lang=cpp`} className="sh-btn sh-sol" title="C++ solution" aria-label={`C++ solution for ${p.title}`}>
                            <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M7 3h7l5 5v13H7z M14 3v5h5 M10 13h6 M10 17h6" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round" strokeLinecap="round" /></svg>
                            <span>C++ solution</span>
                          </Link>
                        </li>
  );
});

/** Striver's A2Z and SDE sheets on one page: pick a sheet, see your progress, work through it topic by topic. */
export default function StriverPage() {
  const [sheet, setSheet] = useState<Sheet>(SHEETS[0]);
  const [ready, setReady] = useState(false);
  const [pages, setPages] = useState<Record<number, ProblemSummary[]>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [reload, setReload] = useState(0);
  const [totals, setTotals] = useState<Map<string, number>>(new Map());
  const [difficulty, setDifficulty] = useState("");
  const [hideSolved, setHideSolved] = useState(false);
  const [q, setQ] = useState("");
  const [open, setOpen] = useState<Set<string>>(new Set()); // topics you expanded; all start collapsed
  const [pop, setPop] = useState(false); // the "Topics" popup
  const [ticked, setTicked] = useState<Set<string>>(new Set()); // problems you ticked by hand, kept on this device
  const [unticked, setUnticked] = useState<Set<string>>(new Set()); // solved problems you chose to untick, kept on this device
  const [revise, setRevise] = useState<Set<string>>(new Set()); // problems you starred to come back to, kept on this device
  const [status, setStatus] = useState<StatusFilter>("");
  const router = useRouter();

  // Which sheet: ?sheet=a2z|sde from a link, else the one you used last time.
  useEffect(() => {
    let s = sheetFromParam(new URLSearchParams(window.location.search).get("sheet"));
    if (!s) { try { s = sheetFromParam(localStorage.getItem(SHEET_KEY)); } catch { /* storage blocked */ } }
    if (s) setSheet(s);
    setReady(true);
  }, []);

  useEffect(() => {
    try { const raw = localStorage.getItem(TICK_KEY); if (raw) setTicked(new Set(JSON.parse(raw) as string[])); } catch { /* storage blocked */ }
    try { const raw = localStorage.getItem(UNTICK_KEY); if (raw) setUnticked(new Set(JSON.parse(raw) as string[])); } catch { /* storage blocked */ }
    try { const raw = localStorage.getItem(REVISE_KEY); if (raw) setRevise(new Set(JSON.parse(raw) as string[])); } catch { /* storage blocked */ }
    try { const raw = localStorage.getItem(OPEN_KEY); if (raw) setOpen(new Set(JSON.parse(raw) as string[])); } catch { /* storage blocked */ }
  }, []);
  const toggleStar = useCallback((p: ProblemSummary) => {
    setRevise((prev) => {
      const n = new Set(prev);
      if (n.has(p.slug)) n.delete(p.slug); else n.add(p.slug);
      try { localStorage.setItem(REVISE_KEY, JSON.stringify([...n])); } catch { /* storage blocked */ }
      return n;
    });
  }, []);
  /** Your own choice wins; with none, a problem you have solved starts ticked. */
  const isDone = (p: ProblemSummary) => ticked.has(p.slug) || (p.status === "SOLVED" && !unticked.has(p.slug));
  const toggleTick = useCallback((p: ProblemSummary) => {
    const wasDone = ticked.has(p.slug) || (p.status === "SOLVED" && !unticked.has(p.slug));
    const on = new Set(ticked), off = new Set(unticked);
    if (wasDone) { on.delete(p.slug); if (p.status === "SOLVED") off.add(p.slug); }
    else { off.delete(p.slug); if (p.status !== "SOLVED") on.add(p.slug); }
    setTicked(on); setUnticked(off);
    try { localStorage.setItem(TICK_KEY, JSON.stringify([...on])); localStorage.setItem(UNTICK_KEY, JSON.stringify([...off])); } catch { /* storage blocked */ }
  }, [ticked, unticked]);

  useEffect(() => {
    swr<{ tag: string; total: number }[]>("/api/topics", (t) => setTotals(new Map(t.map((x) => [x.tag, x.total]))), () => {}).catch(() => {});
  }, []);

  useEffect(() => {
    if (!ready) return;
    let alive = true;
    setPages({}); setError(""); setLoading(true);
    const url = (n: number) => `/api/problems?tag=${sheet.tag}&page=${n}&size=100`;
    (async () => {
      let total = 1;
      await swr<Page<ProblemSummary>>(url(0), (d) => { total = d.totalPages; if (alive) setPages((p) => ({ ...p, 0: d.items })); }, () => {});
      // One after another (not all at once): a free-tier host answers a burst of parallel requests with HTTP 429.
      for (let i = 1; i < total && alive; i++) {
        await swr<Page<ProblemSummary>>(url(i), (d) => { if (alive) setPages((p) => ({ ...p, [i]: d.items })); }, () => {});
      }
    })()
      .catch((e: Error) => { if (alive) setError(e.message || "Could not load the sheet"); })
      .finally(() => { if (alive) setLoading(false); });
    return () => { alive = false; };
  }, [ready, sheet, reload]);

  const choose = (s: Sheet) => {
    setSheet(s); setDifficulty(""); setHideSolved(false); setQ(""); setStatus("");
    try { localStorage.setItem(SHEET_KEY, s.short); } catch { /* storage blocked */ }
    window.history.replaceState(null, "", `/striver?sheet=${s.short.toLowerCase()}`);
  };

  useEffect(() => {
    if (!pop) return;
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") setPop(false); };
    window.addEventListener("keydown", onKey);
    const prev = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => { window.removeEventListener("keydown", onKey); document.body.style.overflow = prev; };
  }, [pop]);

  const all = Object.keys(pages).map(Number).sort((a, b) => a - b).flatMap((k) => pages[k]);
  const solved = all.filter(isDone).length;
  const next = all.find((p) => !isDone(p));
  const text = q.trim().toLowerCase();
  const shown = all.filter((p) => (!difficulty || p.difficulty === difficulty) && (!hideSolved || !isDone(p)) && passesStatus(status, isDone(p), revise.has(p.slug)) && (!text || p.title.toLowerCase().includes(text)));
  const groupTotals = new Map<string, { solved: number; total: number }>();
  for (const p of all) {
    const t = topicOf(p), g = groupTotals.get(t) ?? { solved: 0, total: 0 };
    g.total++; if (isDone(p)) g.solved++;
    groupTotals.set(t, g);
  }
  const lvl = (["EASY", "MEDIUM", "HARD"] as const).map((l) => {
    const ps = all.filter((x) => x.difficulty === l);
    return { l, n: ps.length, dn: ps.filter(isDone).length };
  });
  const left = { EASY: lvl[0].n - lvl[0].dn, MEDIUM: lvl[1].n - lvl[1].dn, HARD: lvl[2].n - lvl[2].dn };
  const leftCount = left.EASY + left.MEDIUM + left.HARD;
  const eta = fmtLeft(minutesLeft(left));
  const randomTodo = () => {
    const todo = all.filter((p) => !isDone(p));
    if (todo.length) router.push(`/problems/${todo[Math.floor(Math.random() * todo.length)].slug}?lang=cpp`);
  };
  const chapters = [...groupTotals.keys()].sort(compareTopics);
  const chapterNo = (topic: string) => String(chapters.indexOf(topic) + 1);
  const saveOpen = (n: Set<string>) => { try { localStorage.setItem(OPEN_KEY, JSON.stringify([...n])); } catch { /* storage blocked */ } return n; };
  const toggleTopic = (topic: string) => setOpen((prev) => { const n = new Set(prev); if (n.has(topic)) n.delete(topic); else n.add(topic); return saveOpen(n); });
  const isOpen = (topic: string) => open.has(topic) || text !== "" || difficulty !== "" || status !== "";
  const jumpTo = (topic: string) => {
    setOpen((prev) => saveOpen(new Set(prev).add(topic)));
    requestAnimationFrame(() => document.getElementById(`ch-${topic}`)?.scrollIntoView({ behavior: "smooth", block: "start" }));
  };
  const groups = new Map<string, ProblemSummary[]>();
  for (const p of shown) { const t = topicOf(p); groups.set(t, [...(groups.get(t) ?? []), p]); }

  return (
    <div className="sh" data-sheet={sheet.short}>
      <TopicCelebration scope={sheet.tag} topics={chapters.map((c) => ({ key: c, label: `Step ${chapterNo(c)}: ${tagLabel(c)}`, solved: groupTotals.get(c)!.solved, total: groupTotals.get(c)!.total }))} />
      <header className="sh-head">
        <h1>Striver Sheets</h1>
        <p className="mute">Striver&apos;s A2Z and SDE sheets, plus Magic 50, topic by topic. Tick a problem when you are done, open the question to solve it in C++, and the answer shows the optimal C++ solution.</p>
      </header>

      <div className="sh-tabs" role="tablist" aria-label="Choose a sheet">
        {SHEETS.map((s) => {
          const n = totals.get(s.tag) ?? (s.tag === sheet.tag && all.length ? all.length : undefined);
          return (
            <button key={s.tag} type="button" role="tab" data-sheet={s.short} aria-selected={s.tag === sheet.tag} className={s.tag === sheet.tag ? "on" : ""} onClick={() => choose(s)}>
              <b>{s.label}</b>{n !== undefined && <span className="sh-n">{n}</span>}
            </button>
          );
        })}
      </div>

      <section className="sh-card" aria-label={`${sheet.full} progress`}>
        <div className="sh-card-top">
          <div>
            <h2>{sheet.full}</h2>
            <p className="mute">{sheet.blurb}</p>
            {all.length > 0 && leftCount > 0 && <p className="sh-eta">{leftCount} left · {eta} of practice{revise.size > 0 ? ` · ${[...revise].filter((x) => all.some((p) => p.slug === x)).length} marked for revision` : ""}</p>}
            {all.length > 0 && next && <p className="sh-upnext"><span className="mute">{solved === 0 ? "First up" : "Up next"}</span> <Link href={`/problems/${next.slug}`}>{next.title}</Link> <span className={`sh-diff ${next.difficulty}`}>{next.difficulty.charAt(0) + next.difficulty.slice(1).toLowerCase()}</span></p>}
          </div>
          {all.length > 0 && (next
            ? <div className="sh-goes"><Link className="sh-go" href={`/problems/${next.slug}`}>{solved === 0 ? "Start" : "Continue"} →</Link><button type="button" className="sh-rand" onClick={randomTodo} title="Open a random problem you have not done yet">🎲 Random</button></div>
            : <span className="sh-done">All solved 🎉</span>)}
        </div>
        {all.length > 0 && (
          <div className="sh-levels">
            {lvl.map(({ l, n, dn }) => (
              <div key={l} className={`sh-lv ${l}`}>
                <span>{cap(l)}</span>
                <b>{dn}<small> / {n}</small></b>
                <div className="sh-bar sm"><i style={{ width: `${n ? (dn / n) * 100 : 0}%` }} /></div>
              </div>
            ))}
          </div>
        )}
        {all.length > 0 && <Ring lvl={lvl} done={solved} total={all.length} />}
      </section>

      {all.length > 0 && (
        <div className="sh-filters">
          <input placeholder="Search this sheet…" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search this sheet" />
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)} aria-label="Difficulty">
            <option value="">All difficulties</option>
            <option value="EASY">Easy</option><option value="MEDIUM">Medium</option><option value="HARD">Hard</option>
          </select>
          <select value={status} onChange={(e) => setStatus(e.target.value as StatusFilter)} aria-label="Status">
            <option value="">Any status</option><option value="todo">To do</option><option value="done">Done</option><option value="revise">★ Revision ({revise.size})</option>
          </select>
          <label className="sh-hide"><input type="checkbox" checked={hideSolved} onChange={(e) => setHideSolved(e.target.checked)} /><i aria-hidden="true" /> Hide done</label>
          <button type="button" className="sh-topicsbtn" onClick={() => setPop(true)} aria-haspopup="dialog">
            <svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h10" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" /></svg>
            Topics
          </button>
          <button type="button" className="sh-expand" onClick={() => setOpen((prev) => saveOpen(prev.size >= chapters.length ? new Set() : new Set(chapters)))}>{open.size >= chapters.length ? "Collapse all" : "Expand all"}</button>
        </div>
      )}

      {all.length > 0 && chapters.length > 1 && (
        <nav className="sh-jump" aria-label="Jump to a topic">
          {chapters.filter((c) => groups.has(c)).map((c) => (
            <button key={c} type="button" onClick={() => jumpTo(c)}><b>{chapterNo(c)}</b>{tagLabel(c)}</button>
          ))}
        </nav>
      )}

      {!all.length && <FreeSpace loading={loading} error={error} onRetry={() => setReload((n) => n + 1)} label="Loading the sheet…" />}
      {all.length > 0 && error && <div className="banner err">{error} <button onClick={() => setReload((n) => n + 1)}>Retry</button></div>}
      {all.length > 0 && shown.length === 0 && <p className="mute sh-empty">Nothing matches those filters.</p>}

      {[...groups.entries()].sort(([a], [b]) => compareTopics(a, b)).map(([topic, items]) => {
        const g = groupTotals.get(topic)!;
        return (
          <details className="sh-group" id={`ch-${topic}`} key={topic} open={isOpen(topic)} style={{ "--p": `${g.total ? (g.solved / g.total) * 100 : 0}%` } as React.CSSProperties}>
            <summary onClick={(e) => { e.preventDefault(); toggleTopic(topic); }}>
              <span className="sh-gname">Step {chapterNo(topic)}: {tagLabel(topic)}</span>
              {(() => {
                const nextIn = all.find((p) => topicOf(p) === topic && !isDone(p));
                return nextIn ? <Link prefetch={false} className="sh-next" href={`/problems/${nextIn.slug}?lang=cpp`} onClick={(e) => e.stopPropagation()} title={`Next: ${nextIn.title}`}>Next →</Link> : <span className="sh-next done">✓ Complete</span>;
              })()}
              <span className="sh-gcount">{g.solved}/{g.total}</span>
            </summary>
            <ul className="sh-list">
              <li className="sh-cols" aria-hidden="true"><span>Done</span><span>Problem</span><span>Level</span><span>Question</span><span>Answer</span></li>
              {(["EASY", "MEDIUM", "HARD"] as const).map((d) => {
                const part = items.filter((p) => p.difficulty === d);
                if (!part.length) return null;
                const done = part.filter(isDone).length;
                return (
                  <li key={d} className="sh-levelwrap">
                    <div className={`sh-level ${d}`}><b>{cap(d)}</b><span>{done}/{part.length}</span></div>
                    <ul className="sh-sublist">
                      {part.map((p) => (
                        <SheetRow key={p.id} p={p} d={d} done={isDone(p)} mine={ticked.has(p.slug)} star={revise.has(p.slug)} onToggle={toggleTick} onStar={toggleStar} />
                      ))}
                    </ul>
                  </li>
                );
              })}
            </ul>
          </details>
        );
      })}

      {pop && (
        <div className="sh-pop" onMouseDown={(e) => { if (e.target === e.currentTarget) setPop(false); }}>
          <div className="sh-pop-card" role="dialog" aria-modal="true" aria-label="Jump to a topic">
            <div className="sh-pop-head">
              <div><b>Topics</b><span>{sheet.label}</span></div>
              <button type="button" className="sh-pop-x" onClick={() => setPop(false)} aria-label="Close" autoFocus>×</button>
            </div>
            <ul className="sh-pop-list">
              {chapters.filter((c) => groups.has(c)).map((c) => {
                const g = groupTotals.get(c)!;
                return (
                  <li key={c}>
                    <button type="button" onClick={() => { setPop(false); jumpTo(c); }}>
                      <span className="n">{chapterNo(c)}</span>
                      <span className="nm">{tagLabel(c)}</span>
                      <span className="bar" aria-hidden="true"><i style={{ width: `${g.total ? (g.solved / g.total) * 100 : 0}%` }} /></span>
                      <span className="ct">{g.solved}/{g.total}</span>
                    </button>
                  </li>
                );
              })}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}
