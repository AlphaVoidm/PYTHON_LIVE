import type { Metadata } from "next";
import Link from "next/link";
import { BookOpen, Layers, MapPin, ScrollText } from "lucide-react";
import { ATLAS_TOTALS, BOOKS, BOOK_LABELS } from "@/lib/sources";

export const metadata: Metadata = {
  title: "Book atlas — Python Live",
  description:
    "Every page of all ten source books, mapped chapter by chapter to the lessons that teach it.",
};

function pct(part: number, whole: number) {
  return `${((part / whole) * 100).toFixed(1)}%`;
}

export default function AtlasPage() {
  const totals = ATLAS_TOTALS;
  return (
    <div className="mx-auto max-w-[1100px] px-4 sm:px-6 py-10">
      <header className="pixel-panel overflow-hidden">
        <div className="px-5 py-4 border-b-2 border-line bg-surface2">
          <p className="font-pixel text-[11px] tracking-widest text-accent">SOURCE ATLAS</p>
          <h1 className="font-display text-3xl font-black mt-1">
            Ten books, {totals.pages.toLocaleString()} pages, none skipped
          </h1>
        </div>
        <div className="p-5 space-y-4 text-[15px] leading-relaxed">
          <p>
            Every PDF chunk of every book was parsed page by page. Each page was
            classified line by line (heading, code, body), given its printed page
            label, and tagged against the curriculum topics using evidence found in
            its own text. The tree below is each book&apos;s own outline, with PDF
            page ranges that tile the book from the first page to the last.
          </p>
          <dl className="grid gap-3 sm:grid-cols-4">
            {[
              { icon: ScrollText, k: "Pages scanned", v: totals.pages.toLocaleString() },
              { icon: BookOpen, k: "Chapters", v: totals.chapters.toLocaleString() },
              { icon: Layers, k: "Sections", v: totals.sections.toLocaleString() },
              {
                icon: MapPin,
                k: "Pages with topic evidence",
                v: `${totals.tagged.toLocaleString()} (${pct(totals.tagged, totals.pages)})`,
              },
            ].map(({ icon: Icon, k, v }) => (
              <div key={k} className="border-2 border-line bg-surface2 px-3 py-2">
                <dt className="flex items-center gap-1.5 text-[11px] uppercase tracking-wide text-muted">
                  <Icon size={13} aria-hidden /> {k}
                </dt>
                <dd className="font-display text-xl font-black tabular-nums">{v}</dd>
              </div>
            ))}
          </dl>
          <p className="text-sm text-muted">
            Pages without topic evidence are front matter, indexes and blank leaves —
            they are still listed under each book so the map stays complete.
          </p>
        </div>
      </header>

      <div className="mt-8 space-y-6">
        {BOOKS.map((book) => (
          <section key={book.id} className="pixel-panel overflow-hidden">
            <header className="flex flex-wrap items-baseline gap-x-3 gap-y-1 px-5 py-3 border-b-2 border-line bg-surface2">
              <span className="font-pixel text-[11px] tracking-widest text-gold">
                {book.id}
              </span>
              <h2 className="font-display text-lg font-black">{book.title}</h2>
              <span className="ml-auto text-xs text-muted tabular-nums">
                {book.pages} pages · {book.chapters.length} chapters ·{" "}
                {book.chapters.reduce((n, c) => n + c.secs.length, 0)} sections ·{" "}
                {book.tagged} tagged
              </span>
            </header>
            <div className="divide-y-2 divide-line/60">
              {book.chapters.map((ch) => (
                <details key={`${ch.t}-${ch.s}`} className="group">
                  <summary className="cursor-pointer list-none px-5 py-2.5 flex flex-wrap items-baseline gap-x-3 hover:bg-surface2">
                    <span className="font-display font-semibold text-sm">{ch.t}</span>
                    <span className="ml-auto font-mono text-[12px] text-muted tabular-nums">
                      pp. {ch.s}–{ch.e}
                    </span>
                  </summary>
                  {ch.secs.length ? (
                    <ul className="px-5 pb-3 space-y-1">
                      {ch.secs.map(([title, s, e]) => (
                        <li key={`${title}-${s}`} className="flex flex-wrap gap-x-2 text-[13px]">
                          <span className="text-foreground/90">{title}</span>
                          <span className="ml-auto font-mono text-[11px] text-muted tabular-nums">
                            pp. {s}–{e}
                          </span>
                        </li>
                      ))}
                    </ul>
                  ) : (
                    <p className="px-5 pb-3 text-[13px] text-muted">
                      No sub-sections in the book&apos;s own outline; pages {ch.s}–{ch.e}.
                    </p>
                  )}
                </details>
              ))}
            </div>
          </section>
        ))}
      </div>

      <footer className="mt-10 pixel-panel p-5 text-sm leading-relaxed">
        <h2 className="font-display text-lg font-black mb-2">How to read this map</h2>
        <p>
          Page numbers are <strong>PDF pages of the local copy of record</strong> — file
          mechanics, not the book&apos;s printed folios. Every lesson shows the chapters
          and page ranges behind it in its right-hand rail (&ldquo;From the books&rdquo;).
          The curriculum itself lives in{" "}
          <Link href="/curriculum" className="underline decoration-2 underline-offset-2 hover:text-accent">
            the learning path
          </Link>
          , and {BOOKS.length} books are represented:{" "}
          {BOOKS.map((b) => BOOK_LABELS[b.id]).join(", ")}.
        </p>
      </footer>
    </div>
  );
}
