"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { ArrowRight, BookOpen, Flag, Lock, Play } from "lucide-react";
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
  introTitle: string;
  lessons?: number;
}

export interface TrailRegion {
  id: string;
  title: string;
  tagline: string;
  accent: string;
  nodes: TrailNode[];
}

type Pt = { left: number; top: number };

const STATUS_LABEL: Record<TrailNode["status"], string> = {
  live: "LIVE",
  next: "NEXT",
  locked: "QUEUED",
};

/** Node positions on the band: two columns, alternating, with a deterministic wobble
 *  so the trail reads as hand-drawn instead of a grid. Percentages of the band box. */
function nodePoints(count: number): Pt[] {
  const rows = Math.max(count - 1, 1);
  return Array.from({ length: count }, (_, i) => {
    const left = i % 2 === 0 ? 27 : 66;
    const wobble = ((i * 37) % 11) - 5;
    return { left: left + wobble, top: 17 + (i * 74) / rows };
  });
}

/** Catmull-Rom through the node points, resampled — the dotted trail of the map. */
function trailPoints(nodes: Pt[]): Pt[] {
  if (nodes.length < 2) return nodes;
  const at = (i: number) => nodes[Math.max(0, Math.min(nodes.length - 1, i))];
  const out: Pt[] = [];
  const steps = 9;
  for (let i = 0; i < nodes.length - 1; i += 1) {
    const p0 = at(i - 1);
    const p1 = at(i);
    const p2 = at(i + 1);
    const p3 = at(i + 2);
    for (let k = 0; k < steps; k += 1) {
      const t = k / steps;
      const t2 = t * t;
      const t3 = t2 * t;
      const f = (a: number, b: number, c: number, d: number) =>
        0.5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t2 + (-a + 3 * b - 3 * c + d) * t3);
      out.push({
        left: f(p0.left, p1.left, p2.left, p3.left),
        top: f(p0.top, p1.top, p2.top, p3.top),
      });
    }
  }
  out.push(nodes[nodes.length - 1]);
  return out;
}

/** Low-opacity pixel silhouettes along the foot of each band (one per region). */
function Scenery({ kind, accent }: { kind: string; accent: string }) {
  const common = {
    className: "absolute inset-x-0 bottom-0 h-[46%] w-full",
    viewBox: "0 0 400 120",
    preserveAspectRatio: "none",
    fill: accent,
    opacity: 0.16,
    "aria-hidden": true,
  } as const;

  if (kind === "forest") {
    return (
      <svg {...common} style={{ shapeRendering: "crispEdges" }}>
        {Array.from({ length: 26 }, (_, i) => {
          const x = i * 16;
          const h = 34 + ((i * 13) % 30);
          return <polygon key={i} points={`${x},120 ${x + 8},${120 - h} ${x + 16},120`} />;
        })}
      </svg>
    );
  }
  if (kind === "city") {
    return (
      <svg {...common} style={{ shapeRendering: "crispEdges" }}>
        {Array.from({ length: 22 }, (_, i) => {
          const w = 10 + ((i * 7) % 8);
          const h = 24 + ((i * 29) % 62);
          return <rect key={i} x={i * 18} y={120 - h} width={w} height={h} />;
        })}
      </svg>
    );
  }
  if (kind === "labs") {
    return (
      <svg {...common} style={{ shapeRendering: "crispEdges" }}>
        {Array.from({ length: 14 }, (_, i) => {
          const x = i * 30;
          const h = 26 + ((i * 17) % 40);
          return (
            <g key={i}>
              <rect x={x} y={120 - h} width={16} height={h} />
              <rect x={x + 5} y={120 - h - 14} width={4} height={14} />
            </g>
          );
        })}
      </svg>
    );
  }
  if (kind === "peaks") {
    return (
      <svg {...common} style={{ shapeRendering: "crispEdges" }}>
        {Array.from({ length: 9 }, (_, i) => {
          const x = i * 46;
          const h = 52 + ((i * 23) % 46);
          return <polygon key={i} points={`${x},120 ${x + 26},${120 - h} ${x + 52},120`} />;
        })}
      </svg>
    );
  }
  // hills
  return (
    <svg {...common} style={{ shapeRendering: "crispEdges" }}>
      <polygon points="0,120 40,74 80,120" />
      <polygon points="60,120 120,52 180,120" />
      <polygon points="150,120 210,80 270,120" />
      <polygon points="240,120 300,60 360,120" />
      <polygon points="330,120 380,92 400,120" />
      <rect x="0" y="112" width="400" height="8" />
    </svg>
  );
}

const SCENERY: Record<string, string> = {
  foundation: "hills",
  swe: "forest",
  de: "city",
  ml: "labs",
  spec: "peaks",
};

function Node({
  node,
  point,
  accent,
  focused,
  onFocus,
  totalDone,
  pythonPct,
}: {
  node: TrailNode;
  point: Pt;
  accent: string;
  focused: boolean;
  onFocus: () => void;
  totalDone: number;
  pythonPct: number;
}) {
  const live = node.status === "live";
  const next = node.status === "next";

  return (
    <Link
      href={node.href}
      prefetch={live || next}
      onMouseEnter={onFocus}
      onFocus={onFocus}
      aria-label={`Level ${String(node.num).padStart(2, "0")} — ${node.title} (${STATUS_LABEL[node.status]})`}
      className="absolute z-10 -translate-x-1/2 -translate-y-1/2 outline-none"
      style={{ left: `${point.left}%`, top: `${point.top}%` }}
    >
      <span className="flex flex-col items-center gap-1.5">
        <span
          className={`relative grid h-11 w-11 place-items-center border-2 font-pixel text-[13px] transition-transform ${
            live
              ? "border-good bg-good/20 text-good ring-2 ring-good/25"
              : next
                ? "border-gold bg-gold/15 text-gold ring-2 ring-gold/25"
                : "border-line bg-surface2 text-muted"
          } ${focused ? "scale-110" : ""}`}
          style={focused && !live && !next ? { borderColor: accent } : undefined}
        >
          {String(node.num).padStart(2, "0")}
          <span
            className={`absolute -right-2 -top-2 grid h-5 w-5 place-items-center border-2 ${
              live
                ? "border-good bg-surface text-good"
                : next
                  ? "border-gold bg-surface text-gold"
                  : "border-line bg-surface text-muted"
            }`}
            aria-hidden
          >
            {live ? <Play size={10} /> : next ? <Flag size={10} /> : <Lock size={10} />}
          </span>
        </span>
        <span className="max-w-[104px] text-center sm:max-w-[136px]">
          <span
            className={`block font-display text-[12px] font-bold leading-tight ${
              live || next || focused ? "text-text" : "text-muted"
            }`}
          >
            {node.title}
          </span>
          {live && node.lessons ? (
            <span className="mt-1 block">
              <span className="block h-1.5 w-full border border-line bg-surface2">
                <span className="block h-full bg-good" style={{ width: `${pythonPct}%` }} />
              </span>
              <span className="mt-0.5 block font-pixel text-[9px] text-muted">
                {totalDone}/{node.lessons}
              </span>
            </span>
          ) : null}
        </span>
      </span>
    </Link>
  );
}

export default function TrailMap({ regions }: { regions: TrailRegion[] }) {
  const { completed } = useProgress();
  const totalDone = Math.min(completed.length, ALL_LESSONS.length);
  const pythonPct = ALL_LESSONS.length ? Math.round((totalDone / ALL_LESSONS.length) * 100) : 0;

  const allNodes = useMemo(() => regions.flatMap((r) => r.nodes), [regions]);
  const initial = allNodes.find((n) => n.status === "next") ?? allNodes.find((n) => n.status === "live") ?? allNodes[0];
  const [focusNum, setFocusNum] = useState<number>(initial?.num ?? 1);
  const focused = allNodes.find((n) => n.num === focusNum) ?? initial;

  // Keep the character animation to a minimum for users who asked for that.
  const [motionOK, setMotionOK] = useState(false);
  useEffect(() => {
    const reduce = window.matchMedia("(prefers-reduced-motion: reduce)");
    setMotionOK(!reduce.matches);
    const onChange = () => setMotionOK(!reduce.matches);
    reduce.addEventListener?.("change", onChange);
    return () => reduce.removeEventListener?.("change", onChange);
  }, []);

  return (
    <div className="flex flex-col gap-5 xl:flex-row xl:items-start">
      <div className="min-w-0 flex-1 space-y-4">
        {regions.map((region) => {
          const points = nodePoints(region.nodes.length);
          const dots = trailPoints(points);
          const height = 190 + region.nodes.length * 62;
          return (
            <section
              key={region.id}
              aria-labelledby={`region-${region.id}`}
              className="relative overflow-hidden border-2 border-line"
              style={{
                height,
                background: `linear-gradient(to bottom, color-mix(in srgb, ${region.accent} 7%, var(--color-surface)) 0%, var(--color-surface) 62%)`,
              }}
            >
              <Scenery kind={SCENERY[region.id] ?? "hills"} accent={region.accent} />

              {/* signpost */}
              <div className="absolute left-3 top-3 z-10 max-w-[62%]">
                <p
                  className="inline-flex items-center gap-1.5 border-2 px-2 py-1 font-display text-[11px] font-bold uppercase tracking-wider"
                  style={{ borderColor: region.accent, color: region.accent, background: "var(--color-surface)" }}
                >
                  <Flag size={11} aria-hidden /> {region.title}
                </p>
                <h2 id={`region-${region.id}`} className="mt-1.5 font-display text-lg font-black leading-tight">
                  {region.tagline}
                </h2>
                <p className="font-pixel text-[9px] tracking-wider text-muted">
                  LEVELS {String(region.nodes[0].num).padStart(2, "0")}–
                  {String(region.nodes[region.nodes.length - 1].num).padStart(2, "0")} · {region.nodes.length} SKILLS
                </p>
              </div>

              {/* the dotted trail */}
              <div aria-hidden className="absolute inset-0">
                {dots.map((dot, i) => (
                  <span
                    key={i}
                    className="absolute h-[3px] w-[3px] -translate-x-1/2 -translate-y-1/2"
                    style={{
                      left: `${dot.left}%`,
                      top: `${dot.top}%`,
                      background: region.accent,
                      opacity: 0.55,
                    }}
                  />
                ))}
              </div>

              {/* nodes */}
              {region.nodes.map((node, i) => (
                <span key={node.num}>
                  <Node
                    node={node}
                    point={points[i]}
                    accent={region.accent}
                    focused={focused?.num === node.num}
                    onFocus={() => setFocusNum(node.num)}
                    totalDone={totalDone}
                    pythonPct={pythonPct}
                  />
                  {node.status === "live" ? (
                    <span
                      aria-hidden
                      className="pointer-events-none absolute z-20"
                      style={{
                        left: `${points[i].left}%`,
                        top: `${points[i].top}%`,
                        transform: "translate(16px, -58px)",
                      }}
                    >
                      <img
                        src="/assets/bundle/green-dino.webp"
                        alt=""
                        className={`block h-9 w-9 object-contain ${motionOK ? "animate-trail-bob" : ""}`}
                        style={{ imageRendering: "pixelated" }}
                      />
                    </span>
                  ) : null}
                </span>
              ))}
            </section>
          );
        })}

        <p className="flex flex-wrap items-center gap-3 text-[11.5px] text-muted">
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 border-2 border-good bg-good/30" aria-hidden /> live — lessons open
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 border-2 border-gold bg-gold/30" aria-hidden /> next to build — needs its books
          </span>
          <span className="inline-flex items-center gap-1.5">
            <span className="h-2.5 w-2.5 border-2 border-line bg-surface2" aria-hidden /> queued on the trail
          </span>
        </p>
      </div>

      {/* spotlight: the node you point at, or the one you are standing on */}
      <aside className="xl:sticky xl:top-20 xl:w-[320px] xl:shrink-0">
        {focused ? (
          <div className="border-2 border-line bg-surface">
            <p
              className="border-b-2 border-line px-3 py-2 font-pixel text-[11px] tracking-[0.15em]"
              style={{ color: focused.status === "live" ? "var(--color-good)" : focused.status === "next" ? "var(--color-gold)" : "var(--color-muted)" }}
            >
              LEVEL {String(focused.num).padStart(2, "0")} · {STATUS_LABEL[focused.status]}
            </p>
            <div className="p-3.5">
              <h3 className="font-display text-xl font-black leading-tight">{focused.title}</h3>
              <p className="mt-1.5 text-[13px] leading-snug text-muted">{focused.why}</p>

              <div className="mt-3 border-2 border-line bg-surface2 p-2.5">
                <p className="font-pixel text-[9px] tracking-wider text-accent">CHAPTER 0 · ORIENTATION</p>
                <p className="mt-1 text-[12.5px] font-display font-bold leading-snug">{focused.introTitle}</p>
              </div>

              <p className="mt-3 flex items-start gap-1.5 text-[11.5px] text-muted">
                <BookOpen size={12} aria-hidden className="mt-0.5 shrink-0" />
                <span>{focused.book}</span>
              </p>

              <Link
                href={focused.href}
                prefetch
                className={`mt-3 inline-flex w-full items-center justify-center gap-1.5 border-2 px-3 py-2 font-display text-[13px] font-bold ${
                  focused.status === "locked"
                    ? "border-line bg-surface2 hover:border-accent"
                    : focused.status === "live"
                      ? "border-good bg-good/15 text-good hover:bg-good/25"
                      : "border-gold bg-gold/15 text-gold hover:bg-gold/25"
                }`}
              >
                {focused.status === "live" ? "Open the level" : "What this level covers"}
                <ArrowRight size={13} aria-hidden />
              </Link>
              <p className="mt-2 text-center text-[10.5px] text-muted">
                Point at any node to preview it.
              </p>
            </div>
          </div>
        ) : null}
      </aside>
    </div>
  );
}
