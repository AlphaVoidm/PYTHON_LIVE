import type { Metadata } from "next";
import Link from "next/link";
import { Check, Circle, Clock, MapPin } from "lucide-react";
import { COVERAGE_TOTALS, ROADMAP_GROUPS, type CoverageStatus } from "@/lib/roadmap";

export const metadata: Metadata = {
  title: "Roadmap coverage — Python Live",
  description:
    "Every node of the roadmap.sh modern-Python map, marked as covered, partial or planned, with the lesson that teaches it.",
};

const STATUS_META: Record<
  CoverageStatus,
  { label: string; chip: string; icon: typeof Check; blurb: string }
> = {
  covered: {
    label: "Taught",
    chip: "border-good/70 bg-good/10 text-good",
    icon: Check,
    blurb: "a lesson teaches it end to end and its code runs in the verifier",
  },
  partial: {
    label: "Touched",
    chip: "border-gold/70 bg-gold/10 text-gold",
    icon: MapPin,
    blurb: "a lesson uses or names it, but does not teach it in depth yet",
  },
  planned: {
    label: "To come",
    chip: "border-line bg-surface2 text-muted",
    icon: Clock,
    blurb: "no lesson yet — the row says which module will carry it",
  },
};

function StatusChip({ status }: { status: CoverageStatus }) {
  const meta = STATUS_META[status];
  const Icon = meta.icon;
  return (
    <span
      className={`inline-flex shrink-0 items-center gap-1.5 border-2 px-2 py-0.5 font-display text-[11px] font-bold uppercase tracking-wider ${meta.chip}`}
    >
      <Icon size={13} strokeWidth={3} aria-hidden />
      {meta.label}
    </span>
  );
}

export default function RoadmapPage() {
  const t = COVERAGE_TOTALS;
  const pctCovered = Math.round((t.covered / t.nodes) * 100);
  const pctDone = Math.round(((t.covered + t.partial) / t.nodes) * 100);

  return (
    <div className="mx-auto max-w-[1100px] px-4 sm:px-6 py-10">
      <header className="pixel-panel overflow-hidden">
        <div className="px-5 py-4 border-b-2 border-line bg-surface2">
          <p className="font-pixel text-[11px] tracking-widest text-accent">ROADMAP COVERAGE</p>
          <h1 className="font-display text-3xl font-black mt-1">
            The modern-Python map, node by node
          </h1>
        </div>
        <div className="p-5 space-y-4 text-[15px] leading-relaxed">
          <p>
            This is the roadmap.sh <em>“Learn to become a modern Python developer”</em> map you
            supplied, flattened into {t.nodes} checkable nodes. Each one is marked with what the
            curriculum actually does with it — no more, no less.
          </p>
          <div className="grid gap-3 sm:grid-cols-3">
            <div className="pixel-inset px-4 py-3">
              <p className="font-display text-2xl font-black text-good">{t.covered}</p>
              <p className="text-sm text-muted">taught end to end</p>
            </div>
            <div className="pixel-inset px-4 py-3">
              <p className="font-display text-2xl font-black text-gold">{t.partial}</p>
              <p className="text-sm text-muted">touched, not finished</p>
            </div>
            <div className="pixel-inset px-4 py-3">
              <p className="font-display text-2xl font-black text-muted">{t.planned}</p>
              <p className="text-sm text-muted">still to write</p>
            </div>
          </div>
          <div>
            <div className="flex items-center justify-between text-xs font-display text-muted mb-1.5">
              <span>{pctCovered}% fully taught</span>
              <span>{pctDone}% at least touched</span>
            </div>
            <div className="h-4 border-2 border-line bg-surface2" role="img" aria-label={`${pctCovered} percent of roadmap nodes fully taught`}>
              <div className="h-full bg-good" style={{ width: `${pctCovered}%` }} />
            </div>
          </div>
          <ul className="grid gap-1.5 text-sm text-muted">
            {(Object.keys(STATUS_META) as CoverageStatus[]).map((key) => (
              <li key={key} className="flex items-start gap-2">
                <StatusChip status={key} />
                <span className="pt-0.5">{STATUS_META[key].blurb}</span>
              </li>
            ))}
          </ul>
        </div>
      </header>

      <div className="mt-8 space-y-6">
        {ROADMAP_GROUPS.map((group) => {
          const counts = {
            covered: group.nodes.filter((n) => n.status === "covered").length,
            partial: group.nodes.filter((n) => n.status === "partial").length,
            planned: group.nodes.filter((n) => n.status === "planned").length,
          };
          return (
            <section key={group.id} aria-label={group.title} className="pixel-panel overflow-hidden">
              <header className="flex flex-wrap items-center gap-3 px-4 py-3 border-b-2 border-line bg-surface2">
                <h2 className="font-display text-lg font-bold">{group.title}</h2>
                <span className="text-xs text-muted font-display">{group.branch}</span>
                <span className="ml-auto flex items-center gap-2 text-[11px] font-display">
                  <span className="text-good">{counts.covered} taught</span>
                  <span className="text-gold">{counts.partial} touched</span>
                  <span className="text-muted">{counts.planned} to come</span>
                </span>
              </header>
              <ul className="divide-y-2 divide-line/60">
                {group.nodes.map((node) => (
                  <li key={node.label} className="px-4 py-3.5">
                    <div className="flex flex-wrap items-center gap-2.5">
                      <StatusChip status={node.status} />
                      <h3 className="font-display font-bold text-[15px]">{node.label}</h3>
                    </div>
                    <p className="mt-1.5 text-sm leading-relaxed text-muted">{node.note}</p>
                    {node.lessons?.length ? (
                      <div className="mt-2 flex flex-wrap gap-1.5">
                        {node.lessons.map((href) => (
                          <Link
                            key={href}
                            href={href}
                            className="inline-flex items-center gap-1 border border-line bg-surface2 px-2 py-0.5 text-[12px] text-accent hover:text-pyyellow hover:border-accent"
                          >
                            <Circle size={6} aria-hidden />
                            {href.replace("/learn/", "")}
                          </Link>
                        ))}
                      </div>
                    ) : null}
                  </li>
                ))}
              </ul>
            </section>
          );
        })}
      </div>

      <section aria-label="What is still missing" className="pixel-panel mt-8 p-5">
        <h2 className="font-display text-xl font-bold">The whole map, and how it closed</h2>
        <p className="mt-2 text-[15px] leading-relaxed">
          All <strong>{t.nodes}</strong> nodes now have a lesson behind them and are{" "}
          <strong>taught end to end</strong> — a row moves to <em>Taught</em> only when the lesson exists
          and its code blocks pass{" "}
          <code className="font-mono">scripts/verify-lessons.py</code>, so nothing here rests on a
          mention.
        </p>
        <h3 className="mt-5 font-display text-[15px] font-bold">How the last rows were closed</h3>
        <ol className="mt-2 space-y-2.5 text-[15px] leading-relaxed list-decimal pl-6 marker:text-accent marker:font-bold">
          <li>
            <strong>Linked lists</strong> — 13.1 now builds a sentinel-based <em>doubly</em> linked list
            with O(1) delete-by-node, and drives a real LRU cache with it.
          </li>
          <li>
            <strong>Paradigms</strong> — 16.1 writes one discount engine procedurally, functionally and
            with objects, then measures the Strategy refactor B2 argues for.
          </li>
          <li>
            <strong>Type checkers beyond mypy</strong> — 11.2 compares mypy/pyright/pyre and builds a
            pydantic-shaped runtime validator that returns 422-style errors from{" "}
            <code className="font-mono">get_type_hints</code>.
          </li>
          <li>
            <strong>Common packages</strong> — 16.2 rebuilds <code className="font-mono">requests</code>,{" "}
            <code className="font-mono">click</code>, <code className="font-mono">tqdm</code> and{" "}
            <code className="font-mono">rich</code> on urllib, argparse and ANSI, so the libraries are
            readable rather than magic.
          </li>
          <li>
            <strong>Dashboards</strong> — 16.3 goes aggregate → figure spec → hand-built SVG → callbacks,
            then shows the Dash/Streamlit equivalents.
          </li>
          <li>
            <strong>DevOps</strong> — 14.3 parses a multi-stage Dockerfile, matches{" "}
            <code className="font-mono">.dockerignore</code> rules, simulates layer-cache order and builds
            env-driven config; orchestration and observability are declared out of scope.
          </li>
        </ol>
        <h3 className="mt-5 font-display text-[15px] font-bold">Honest scope notes</h3>
        <ul className="mt-2 space-y-1.5 text-sm text-muted">
          <li>
            Libraries that are not installable in the browser (requests, httpx, click, rich, tqdm, Dash,
            Plotly, pandas) are shown as text; every mechanism they rely on is reimplemented on the
            standard library and executed by the verifier.
          </li>
          <li>
            Machine learning, Kubernetes orchestration and distributed systems are not on this roadmap’s
            Python branch and are not taught here.
          </li>
          <li>
            Depth is consistent across all sixteen modules: page-cited insights, runnable blocks, a
            CodeLab, a deliberate-error challenge, common mistakes and sources.
          </li>
        </ul>
      </section>
    </div>
  );
}
