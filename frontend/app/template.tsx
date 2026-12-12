"use client";

import { useEffect } from "react";

/** A template (unlike a layout) is re-created on every navigation, which makes it the place to replay the page fade-in.
 *  It animates <main> itself instead of wrapping the page in another element, so no existing layout rule is affected. */
export default function Template({ children }: { children: React.ReactNode }) {
  useEffect(() => {
    const main = document.getElementById("main");
    if (!main) return;
    main.classList.remove("dyn-enter");
    void main.offsetWidth;                      // restart the animation if it is already there
    main.classList.add("dyn-enter");
    const t = window.setTimeout(() => main.classList.remove("dyn-enter"), 400);
    return () => window.clearTimeout(t);
  }, []);
  return <>{children}</>;
}
