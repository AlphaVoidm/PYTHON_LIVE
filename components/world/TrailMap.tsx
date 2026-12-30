"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { BookOpen, Flag, Lock, Play, Sparkles } from "lucide-react";
import { useProgress } from "@/lib/progress";
import { ALL_LESSONS } from "@/lib/curriculum";

export interface TrailNode {
  num: number;
  slug: string;
  title: string;
  phase: string;
  status: "live" | "next" | "locked";
  href: string;
  book: string;
  why: string;
  lessons?: number;
}

export interface TrailRegion {
  id: string;
  title: string;
  tagline: string;
  accent: string;
  nodes: TrailNode[];
}

const STATUS_LABEL: Record<TrailNode["status"], string> = {
  live: "LIVE",
  next: "NEXT",
  locked: "QUEUED",
};

export default function TrailMap({ regions }: { regions: TrailRegion[] }) {
  const { completed } = useProgress();
  const [direction, setDirection] = useState<"down" | "up">("down");
  const [motionOK, setMotionOK] = useState(true);
  const lastY = useRef(0);
  const frame = useRef<number | null>(null);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    setMotionOK(!reduce.matches);
    const onChange = () => setMotionOK(!reduce.matches);
    reduce.addEventListener?.("change", onChange);

    lastY.current = window.scrollY;
    const onScroll = () => {
      if (frame.current !== null) return;
      frame.current = window.requestAnimationFrame(() => {
        frame.current = null;
        const y = window.scrollY;
        const delta = y - lastY.current;
        if (Math.abs(delta) > 6) {
          lastY.current = y;
          setDirection(delta > 0 ? "down" : "up");
        }
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => {
      window.removeEventListener("scroll", onScroll);
      reduce.removeEventListener?.("change", onChange);
      if (frame.current !== null) window.cancelAnimationFrame(frame.current);
    };
  }, []);

  const totalDone = Math.min(completed.length, ALL_LESSONS.length);
  const pythonPct = Math.round((totalDone / ALL_LESSONS.length) * 100);

  return (
    <div className="relative">
      {/* The trail spine + the walker: one sticky element so the map scrolls past the character. */}
      <div aria-hidden className="pointer-events-none absolute inset-y-0 left-1/2 hidden w-0 -translate-x-1/2 md:block">
        <div className="h-full w-[3px] mx-auto bg-[repeating-linear-gradient(to_bottom,var(--color-line)_0_10px,transparent_10px_20px)] opacity-70" />
        <div className="sticky top-[38vh] -mt-[100vh] flex justify-center">
          <span
            className={`block h-10 w-10 -translate-y-1/2 ${
              motionOK ? (direction === "down" ? "animate-trail-step" : "animate-trail-step-up") : ""
            }`}
            style={{ imageRendering: "pixelated" }}
          >
            <img
              src="/assets/bundle/green-dino.webp"
              alt=""
              width={40}
              height={40}
              className="h-10 w-10 object-contain"
              style={{ imageRendering: "pixelated", transform: direction === "up" ? "scaleX(-1)" : undefined }}
            />
          </span>
        </div>
      </div>

      <div className="space-y-10 sm:space-y-14">
        {regions.map((region) => {
          const done = region.nodes.filter((n) => n.status === "live").length;
          return (
            <section key={region.id} aria-labelledby={`region-${region.id}`} className="relative">
              <header className="mx-auto max-w-3xl text-center">
                <p className="font-pixel text-[10px] tracking-[0.2em]" style={{ color: region.accent }}>
                  REGION · {region.nodes.length} SKILLS
                </p>
                <h2 id={`region-${region.id}`} className="font-display text-2xl sm:text-3xl font-black mt-1">
                  {region.title}
                </h2>
                <p className="text-muted text-sm mt-1">{region.tagline}</p>
                {done > 0 ? (
                  <p className="mt-2 inline-flex items-center gap-1.5 border-2 border-good/60 bg-good/10 px-2 py-0.5 text-[11px] font-display text-good">
                    <Sparkles size={12} aria-hidden /> {done} of {region.nodes.length} live
                  </p>
                ) : null}
              </header>

              <ol className="mt-6 space-y-3">
                {region.nodes.map((node, index) => {
                  const side = index % 2 === 0 ? "md:mr-auto md:pr-[calc(50%+28px)]" : "md:ml-auto md:pl-[calc(50%+28px)]";
                  const isLive = node.status === "live";
                  const isNext = node.status === "next";
                  return (
                    <li key={node.num} className={`relative w-full md:w-1/2 ${side}`}>
                      {/* connector to the spine */}
                      <span
                        aria-hidden
                        className={`absolute top-6 hidden h-[3px] w-7 bg-line md:block ${
                          index % 2 === 0 ? "right-0 translate-x-full" : "left-0 -translate-x-full"
                        }`}
                      />
                      <Link
                        href={node.href}
                        prefetch={isLive || isNext}
                        className={`group block border-2 p-3.5 transition-colors ${
                          isLive
                            ? "border-good/70 bg-good/10 hover:bg-good/15"
                            : isNext
                              ? "border-gold/70 bg-gold/10 hover:bg-gold/15"
                              : "border-line bg-surface hover:border-accent/60 hover:bg-surface2"
                        }`}
                        aria-label={`Level ${node.num}: ${node.title}`}
                      >
                        <div className="flex items-start gap-3">
                          <span
                            className={`mt-0.5 inline-flex h-8 w-9 shrink-0 items-center justify-center border-2 font-pixel text-[12px] ${
                              isLive ? "border-good/70 text-good" : isNext ? "border-gold/70 text-gold" : "border-line text-muted"
                            }`}
                          >
                            {String(node.num).padStart(2, "0")}
                          </span>
                          <div className="min-w-0 flex-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <h3 className="font-display font-bold text-[15px] leading-tight">{node.title}</h3>
                              <span
                                className={`inline-flex items-center gap-1 border px-1.5 py-0.5 text-[10px] font-display tracking-wider ${
                                  isLive
                                    ? "border-good/60 text-good"
                                    : isNext
                                      ? "border-gold/60 text-gold"
                                      : "border-line text-muted"
                                }`}
                              >
                                {isLive ? <Play size={10} aria-hidden /> : isNext ? <Flag size={10} aria-hidden /> : <Lock size={10} aria-hidden />}
                                {STATUS_LABEL[node.status]}
                              </span>
                            </div>
                            <p className="mt-1 line-clamp-2 text-[12.5px] leading-snug text-muted">{node.why}</p>

                            {isLive && node.lessons ? (
                              <div className="mt-2">
                                <div className="flex items-center justify-between text-[10px] font-display text-muted">
                                  <span>
                                    {totalDone}/{node.lessons} lessons
                                  </span>
                                  <span>{pythonPct}%</span>
                                </div>
                                <div className="mt-1 h-2 border border-line bg-surface2">
                                  <div className="h-full bg-good" style={{ width: `${pythonPct}%` }} />
                                </div>
                              </div>
                            ) : (
                              <p className="mt-2 inline-flex items-center gap-1.5 text-[11px] text-muted">
                                <BookOpen size={11} aria-hidden />
                                <span className="truncate">{node.book}</span>
                              </p>
                            )}
                          </div>
                        </div>
                      </Link>
                    </li>
                  );
                })}
              </ol>
            </section>
          );
        })}
      </div>
    </div>
  );
}
