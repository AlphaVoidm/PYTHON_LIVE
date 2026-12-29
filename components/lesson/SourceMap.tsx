import Link from "next/link";
import { Library } from "lucide-react";
import { BOOK_LABELS, sourcesFor } from "@/lib/sources";

/**
 * "From the books" panel: the exact book chapters and PDF pages the page scan
 * matched to this lesson. Every page of all ten books is scanned, so this is a
 * pointer into a complete map rather than a reading sample.
 */
export default function SourceMap({
  moduleSlug,
  lessonSlug,
}: {
  moduleSlug: string;
  lessonSlug: string;
}) {
  const refs = sourcesFor(moduleSlug, lessonSlug);
  if (!refs.length) return null;
  return (
    <section aria-label="Sources behind this lesson" className="pixel-panel overflow-hidden">
      <header className="flex items-center gap-2 px-4 py-2.5 border-b-2 border-line bg-surface2">
        <Library size={15} className="text-accent" aria-hidden />
        <span className="font-pixel text-[11px] tracking-wider text-accent">
          FROM THE BOOKS
        </span>
      </header>
      <ul className="p-4 space-y-2.5 text-[13px] leading-snug">
        {refs.map((r) => (
          <li key={`${r.b}-${r.h}`} className="border-l-2 border-line pl-3">
            <span className="font-display font-bold">{r.b}</span>{" "}
            <span className="text-muted">{BOOK_LABELS[r.b] ?? ""}</span>
            <div className="font-semibold">{r.h || "chapter"}</div>
            <div className="text-muted tabular-nums">
              PDF pp. {r.p}–{r.q} · {r.n} matching page{r.n === 1 ? "" : "s"}
            </div>
          </li>
        ))}
      </ul>
      <div className="px-4 pb-4">
        <Link
          href="/atlas"
          className="font-display text-xs font-bold underline decoration-2 underline-offset-2 hover:text-accent"
        >
          Open the full book atlas →
        </Link>
      </div>
    </section>
  );
}
