"use client";

import { useEffect, useRef, useState } from "react";
import type { ToastKind } from "@/lib/toast";

interface Item { id: number; message: string; kind: ToastKind }

/** Listens for toast() calls and shows up to three messages at once, each for a couple of seconds. Announced politely to screen readers. */
export default function Toaster() {
  const [items, setItems] = useState<Item[]>([]);
  const next = useRef(1);

  useEffect(() => {
    const onToast = (e: Event) => {
      const { message, kind } = (e as CustomEvent<{ message: string; kind: ToastKind }>).detail;
      const id = next.current++;
      setItems((cur) => [...cur.slice(-2), { id, message, kind }]);
      window.setTimeout(() => setItems((cur) => cur.filter((t) => t.id !== id)), 2600);
    };
    window.addEventListener("lc-toast", onToast);
    return () => window.removeEventListener("lc-toast", onToast);
  }, []);

  return (
    <div className="toasts" role="status" aria-live="polite">
      {items.map((t) => (
        <div key={t.id} className={`toast ${t.kind}`}>
          <span className="toast-dot" aria-hidden="true" />
          {t.message}
        </div>
      ))}
    </div>
  );
}
