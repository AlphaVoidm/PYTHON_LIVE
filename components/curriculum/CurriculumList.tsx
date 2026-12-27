"use client";

import Link from "next/link";
import { ArrowRight, Check, Circle, Lock } from "lucide-react";
import { ALL_LESSONS, MODULES } from "@/lib/curriculum";
import { lessonId, useProgress } from "@/lib/progress";
import { cn } from "@/lib/utils";

export default function CurriculumList() {
  const { completed, isComplete } = useProgress();
  const firstOpenIdx = ALL_LESSONS.findIndex(
    (l) => !isComplete(lessonId(l.moduleSlug, l.slug)),
  );

  return (
    <div className="space-y-8">
      <p className="text-sm text-muted" role="status">
        {completed.length} of {ALL_LESSONS.length} lessons complete
        {firstOpenIdx >= 0
          ? ` — next up: “${ALL_LESSONS[firstOpenIdx].title}”`
          : " — path cleared!"}
      </p>
      {MODULES.map((mod) => (
        <section key={mod.slug} aria-labelledby={`mod-${mod.slug}`} className="pixel-panel p-5 sm:p-6">
          <p className="font-pixel text-[11px] text-pyblue tracking-wider">
            DISTRICT {String(mod.order).padStart(2, "0")} · {mod.tagline.toUpperCase()}
          </p>
          <h2 id={`mod-${mod.slug}`} className="font-display font-bold text-2xl mt-2">
            {mod.title}
          </h2>
          <p className="text-muted mt-2 max-w-2xl">{mod.description}</p>

          <ol className="relative mt-6 ml-3 border-l-[3px] border-dashed border-line pl-7 space-y-4">
            {mod.lessons.map((lesson) => {
              const globalIdx = ALL_LESSONS.findIndex((l) => l.href === lesson.href);
              const done = isComplete(lessonId(lesson.moduleSlug, lesson.slug));
              const isNext = globalIdx === firstOpenIdx;
              const prevDone =
                globalIdx === 0 ||
                isComplete(
                  lessonId(
                    ALL_LESSONS[globalIdx - 1].moduleSlug,
                    ALL_LESSONS[globalIdx - 1].slug,
                  ),
                );
              return (
                <li key={lesson.href} className="relative">
                  <span
                    aria-hidden
                    className={cn(
                      "absolute -left-[37px] top-3 grid place-items-center w-6 h-6 border-2 border-line",
                      done
                        ? "bg-good text-black"
                        : isNext
                          ? "bg-pyyellow text-black"
                          : "bg-surface2 text-muted",
                    )}
                  >
                    {done ? (
                      <Check size={14} strokeWidth={3.5} />
                    ) : (
                      <Circle size={8} fill="currentColor" />
                    )}
                  </span>
                  <Link
                    href={lesson.href}
                    aria-current={isNext ? "step" : undefined}
                    className={cn(
                      "block border-2 bg-surface2 px-4 py-4 hover:border-pyyellow",
                      isNext ? "border-pyyellow" : "border-line",
                    )}
                  >
                    <span className="flex items-start justify-between gap-3">
                      <span>
                        <span className="font-pixel text-[10px] text-muted block mb-1">
                          LESSON {mod.order}.{lesson.order}
                          {done ? " · DONE" : isNext ? " · YOU ARE HERE" : ""}
                        </span>
                        <span className="font-display font-bold text-lg leading-snug block">
                          {lesson.title}
                        </span>
                        <span className="text-muted block mt-1 leading-relaxed">
                          {lesson.summary}
                        </span>
                      </span>
                      <span className="shrink-0 flex flex-col items-end gap-2 pt-1">
                        {done ? (
                          <Check className="text-good" size={20} aria-label="complete" />
                        ) : !prevDone ? (
                          <Lock className="text-muted" size={18} aria-label="previous lesson not finished yet" />
                        ) : (
                          <ArrowRight className="text-pyblue" size={20} />
                        )}
                      </span>
                    </span>
                    {!prevDone && !done ? (
                      <span className="flex items-center gap-1.5 text-sm text-warn mt-2">
                        <Lock size={14} /> Finish the previous lesson first — it
                        teaches what this one builds on. (You can peek, but
                        the path honours order.)
                      </span>
                    ) : null}
                  </Link>
                </li>
              );
            })}
          </ol>
        </section>
      ))}
    </div>
  );
}
