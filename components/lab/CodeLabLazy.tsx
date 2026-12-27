"use client";

import dynamic from "next/dynamic";
import { useEffect, useRef, useState, type ComponentProps } from "react";
import { FlaskConical } from "lucide-react";

type CodeLabProps = ComponentProps<typeof import("./CodeLab").default>;

/**
 * Monaco is heavy (~several MB of JS/CSS/workers). The dynamic chunk is
 * only requested once a lab approaches the viewport (600px margin), so a
 * lesson page downloads no editor code at all until the reader scrolls
 * near the first bench.
 */
const CodeLab = dynamic(() => import("./CodeLab"), { ssr: false });

export default function CodeLabLazy(props: CodeLabProps) {
  const wrapRef = useRef<HTMLDivElement | null>(null);
  const [nearViewport, setNearViewport] = useState(false);

  useEffect(() => {
    const el = wrapRef.current;
    if (!el || typeof IntersectionObserver === "undefined") {
      setNearViewport(true);
      return;
    }
    const io = new IntersectionObserver(
      (entries) => {
        if (entries.some((e) => e.isIntersecting)) {
          setNearViewport(true);
          io.disconnect();
        }
      },
      { rootMargin: "600px" },
    );
    io.observe(el);
    return () => io.disconnect();
  }, []);

  return (
    <div ref={wrapRef} data-lesson-section="code">
      {nearViewport ? (
        <CodeLab {...props} />
      ) : (
        <div className="pixel-panel my-6 p-6 min-h-[320px] flex items-center gap-3 text-muted">
          <FlaskConical size={19} aria-hidden />
          <span className="font-display">Setting up the bench…</span>
        </div>
      )}
    </div>
  );
}
