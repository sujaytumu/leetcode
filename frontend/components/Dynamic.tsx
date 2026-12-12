"use client";

import { useEffect, useRef, useState } from "react";

/** Elements that fade and rise into view when you scroll down to them. */
const REVEAL = ".card, .plist-item, .sh-group";

/**
 * Small, global bits of motion: a reading-progress bar, scroll-reveal for cards, a pointer-following glow on cards
 * (the CSS reads --mx/--my) and a back-to-top button. Decorative motion is skipped for people who prefer reduced motion
 * (the progress bar and the button stay, because they help rather than decorate).
 */
export default function Dynamic() {
  const bar = useRef<HTMLDivElement>(null);
  const [showTop, setShowTop] = useState(false);

  useEffect(() => {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const canHover = window.matchMedia("(hover: hover)").matches;

    // ---- progress bar + back-to-top
    let raf = 0;
    const onScroll = () => {
      if (raf) return;
      raf = requestAnimationFrame(() => {
        raf = 0;
        const el = document.documentElement;
        const max = el.scrollHeight - el.clientHeight;
        const p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
        if (bar.current) {
          bar.current.style.setProperty("--p", String(p));
          if (p < 0.005) bar.current.setAttribute("data-idle", ""); else bar.current.removeAttribute("data-idle");
        }
        setShowTop(window.scrollY > 700);
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    window.addEventListener("resize", onScroll, { passive: true });
    onScroll();

    // ---- scroll reveal: only cards that start below the fold are hidden, and they are revealed again as they scroll in
    let io: IntersectionObserver | null = null;
    let mo: MutationObserver | null = null;
    let scanRaf = 0;
    if (!reduce && "IntersectionObserver" in window) {
      io = new IntersectionObserver((entries) => {
        for (const e of entries) {
          if (!e.isIntersecting) continue;
          const el = e.target as HTMLElement;
          io?.unobserve(el);
          el.classList.add("rv-in");
          window.setTimeout(() => { el.classList.remove("rv", "rv-in"); el.style.removeProperty("--rvd"); }, 900);
        }
      }, { rootMargin: "0px 0px -6% 0px", threshold: 0.04 });
      const scan = () => {
        scanRaf = 0;
        let order = 0;
        document.querySelectorAll<HTMLElement>(REVEAL).forEach((el) => {
          if (el.dataset.rv) return;
          el.dataset.rv = "1";
          if (el.getBoundingClientRect().top < window.innerHeight) return;   // already on screen: leave it alone
          el.style.setProperty("--rvd", `${Math.min(order++ * 45, 270)}ms`);
          el.classList.add("rv");
          io?.observe(el);
        });
      };
      const schedule = () => { if (!scanRaf) scanRaf = requestAnimationFrame(scan); };
      mo = new MutationObserver(schedule);
      mo.observe(document.body, { childList: true, subtree: true });
      schedule();
    }

    // ---- pointer glow on cards
    const onMove = (e: PointerEvent) => {
      const card = (e.target as Element | null)?.closest<HTMLElement>(".card");
      if (!card) return;
      const r = card.getBoundingClientRect();
      card.style.setProperty("--mx", `${e.clientX - r.left}px`);
      card.style.setProperty("--my", `${e.clientY - r.top}px`);
    };
    if (!reduce && canHover) document.addEventListener("pointermove", onMove, { passive: true });

    return () => {
      window.removeEventListener("scroll", onScroll);
      window.removeEventListener("resize", onScroll);
      document.removeEventListener("pointermove", onMove);
      if (raf) cancelAnimationFrame(raf);
      if (scanRaf) cancelAnimationFrame(scanRaf);
      io?.disconnect();
      mo?.disconnect();
    };
  }, []);

  return (
    <>
      <div className="dyn-progress" data-idle="" ref={bar} aria-hidden="true"><i /></div>
      <button type="button" className={`dyn-top${showTop ? " show" : ""}`} aria-label="Back to top" tabIndex={showTop ? 0 : -1}
        onClick={() => window.scrollTo({ top: 0, behavior: "smooth" })}>↑</button>
    </>
  );
}
