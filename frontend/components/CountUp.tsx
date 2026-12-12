"use client";

import { useEffect, useLayoutEffect, useRef, useState } from "react";

/** useLayoutEffect on the client (so the reset to 0 happens before the first paint), a plain effect while rendering on the server. */
const useIsoLayoutEffect = typeof window === "undefined" ? useEffect : useLayoutEffect;

/** A whole number that counts up from 0 the first time it has a positive value. Shows the final value straight away for reduced motion. */
export default function CountUp({ value, duration = 900 }: { value: number; duration?: number }) {
  const [shown, setShown] = useState(value);
  const finished = useRef(false);

  useIsoLayoutEffect(() => {
    if (finished.current || !Number.isFinite(value) || value <= 0 || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setShown(value);
      return;
    }
    let raf = 0, start = 0;
    setShown(0);
    const tick = (t: number) => {
      if (!start) start = t;
      const k = Math.min(1, (t - start) / duration);
      setShown(Math.round(value * (1 - Math.pow(1 - k, 3))));
      if (k < 1) raf = requestAnimationFrame(tick); else finished.current = true;
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [value, duration]);

  return <>{shown}</>;
}
