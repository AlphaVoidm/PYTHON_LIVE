"use client";

import Link from "next/link";
import { ArrowRight, CheckCircle2, Play } from "lucide-react";
import { ALL_LESSONS } from "@/lib/curriculum";
import { lessonId, useProgress } from "@/lib/progress";
import { Ascii } from "ascii.rest/react";

export function ContinueCard() {
  const { completed, isComplete } = useProgress();
  const next = ALL_LESSONS.find(
    (l) => !isComplete(lessonId(l.moduleSlug, l.slug)),
  );

  if (!next) {
    return (
      <div className="pixel-panel p-5">
        <p className="font-pixel text-pyyellow text-sm mb-2">PATH CLEAR!</p>
        <p className="text-muted">
          You finished every lesson in Module 01. New districts are being
          built — revisit any lesson from the path.
        </p>
        <Link
          href="/curriculum"
          className="inline-flex items-center gap-2 mt-4 font-display font-bold text-pyblue hover:underline"
        >
          Back to the path <ArrowRight size={17} />
        </Link>
      </div>
    );
  }

  return (
    <div className="pixel-panel p-5">
      <p className="font-pixel text-pyyellow text-sm mb-2">
        {completed.length === 0 ? "START HERE" : "CONTINUE"}
      </p>
      <p className="font-display text-xl font-bold leading-snug">{next.title}</p>
      <p className="text-muted mt-2">{next.summary}</p>
      <Link
        href={next.href}
        className="pixel-press inline-flex items-center gap-2 mt-4 min-h-11 px-4 border-2 border-line bg-pyyellow text-[#1a1400] font-display font-bold"
      >
        <Play size={17} /> Open the lesson
      </Link>
      <p className="text-xs text-muted mt-3">
        {completed.length} of {ALL_LESSONS.length} lessons complete
      </p>
    </div>
  );
}

/** ascii.rest motif (plays only on-screen; still frame under reduced motion). */
export function TerminalMotif() {
  return (
    // .ascii-fit (globals.css) caps the art's font size and clips overflow,
    // and the parent grid cell is min-w-0 — without those, the wide ASCII
    // block blew out the grid and overlapped the neighbouring panel.
    <div aria-hidden className="ascii-fit w-full min-w-0 text-accent">
      <Ascii piece="terminal" />
    </div>
  );
}

export function CompletedBadge() {
  return (
    <span className="inline-flex items-center gap-1.5 text-good font-display text-sm font-semibold">
      <CheckCircle2 size={16} /> Complete
    </span>
  );
}
