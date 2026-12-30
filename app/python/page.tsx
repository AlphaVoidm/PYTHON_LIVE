import Link from "next/link";
import { ArrowRight, FlaskConical, GitBranch, Eye } from "lucide-react";
import PixelWorkshop from "@/components/home/PixelWorkshop";
import { PixelLandscape } from "@/components/art/PixelArt";
import { ContinueCard, TerminalMotif } from "@/components/home/HomeWidgets";
import { MODULES } from "@/lib/curriculum";
import HomeReveal from "@/components/home/HomeReveal";

export const metadata = {
  title: "Python Live — level 01 of ASCENT",
  description:
    "The whole Python language as 48 verified lessons: names and objects, collections, control flow, functions, errors, files, modules, OOP, iteration, testing, plus algorithms, tooling and the web layer.",
};

export default function PythonLiveHub() {
  const mod = MODULES[0];
  return (
    <div className="mx-auto max-w-6xl px-4 sm:px-6 py-8 sm:py-12">
      <nav aria-label="Breadcrumb" className="mb-4 flex flex-wrap items-center gap-2 text-[12px] text-muted">
        <Link href="/" className="hover:text-accent">
          Trail
        </Link>
        <span aria-hidden>/</span>
        <Link href="/levels/1" className="hover:text-accent">
          Level 01
        </Link>
        <span aria-hidden>/</span>
        <span className="text-text">Python Live</span>
      </nav>
      <section
        data-reveal
        aria-label="Python Live in a pixel night landscape"
        className="pixel-panel relative overflow-hidden mb-6 h-60 sm:h-[288px]"
      >
        <PixelLandscape className="absolute inset-0 h-full w-full" />
        <span className="absolute bottom-3 left-3 inline-flex items-center gap-2 border-2 border-line bg-surface/90 px-2.5 py-1.5 font-pixel text-[10px] sm:text-[11px] tracking-wider text-accent">
          <span aria-hidden className="inline-block w-2 h-3.5 bg-pyyellow animate-caret" />
          PYTHON LIVE · MODULE 01 OPEN
        </span>
      </section>
      <div data-reveal className="grid lg:grid-cols-5 gap-6 items-stretch">
        <section className="lg:col-span-3 pixel-panel p-5 sm:p-7 relative overflow-hidden min-w-0">
          <p className="font-pixel text-pyblue text-xs tracking-wider mb-3">
            MODULE 01 · OPEN NOW
          </p>
          <h1 className="font-display font-bold text-3xl sm:text-5xl leading-[1.08]">
            Learn Python like it&apos;s a place you can walk around in.
          </h1>
          <p className="text-muted text-lg mt-4 max-w-xl">
            Not syntax flashcards — a workshop bench where you run real
            Python, watch names point at objects, and see exactly why
            programs behave the way they do.
          </p>
          <div className="mt-6">
            <ContinueCard />
          </div>
        </section>
        <div
          data-reveal
          className="lg:col-span-2 pixel-panel overflow-hidden min-w-0 self-start"
        >
          <PixelWorkshop className="block w-full h-auto aspect-[16/9]" />
          <p className="px-4 py-2.5 text-xs text-muted border-t-2 border-line bg-surface flex items-center gap-2">
            <span
              aria-hidden
              className="inline-block w-2.5 h-3.5 bg-pyyellow animate-caret"
            />
            The Night Lab bench — lesson 1.2 starts right here.
          </p>
        </div>
      </div>

      <section data-reveal className="mt-10" aria-labelledby="how-heading">
        <h2 id="how-heading" className="font-display font-bold text-2xl mb-4">
          How this workshop works
        </h2>
        <div className="grid sm:grid-cols-3 gap-4">
          {[
            {
              icon: FlaskConical,
              title: "Run real Python",
              body: "Every lesson has a working lab: genuine CPython 3.13 running in your browser. No simulator, no fake output — predictions meet reality.",
            },
            {
              icon: Eye,
              title: "See the machine",
              body: "Names, objects, mutation — visualised step by step from the same state model that drives the explanation. If the diagram and the code ever disagreed, the lesson would fail review.",
            },
            {
              icon: GitBranch,
              title: "Predict first",
              body: "Most exercises ask what you think happens before showing the result. Being wrong in private is how the mental model gets fixed for good.",
            },
          ].map(({ icon: Icon, title, body }) => (
            <article key={title} className="pixel-panel p-5">
              <Icon size={22} className="text-pyblue mb-3" aria-hidden />
              <h3 className="font-display font-bold text-lg">{title}</h3>
              <p className="text-muted mt-2 leading-relaxed">{body}</p>
            </article>
          ))}
        </div>
      </section>

      <section data-reveal className="mt-10 grid lg:grid-cols-5 gap-6 items-stretch">
        <div className="lg:col-span-3 pixel-panel p-5 sm:p-6 min-w-0">
          <p className="font-pixel text-[11px] text-pyblue tracking-wider">
            DISTRICT 01
          </p>
          <h2 className="font-display font-bold text-2xl mt-2">{mod.title}</h2>
          <p className="text-muted mt-2">{mod.description}</p>
          <ol className="mt-4 space-y-2">
            {mod.lessons.map((l) => (
              <li key={l.href}>
                <Link
                  href={l.href}
                  className="flex items-center justify-between gap-3 border-2 border-line bg-surface2 px-4 py-3 hover:border-pyyellow"
                >
                  <span>
                    <span className="font-pixel text-[10px] text-muted block">
                      {mod.order}.{l.order}
                    </span>
                    <span className="font-display font-semibold">{l.shortTitle}</span>
                  </span>
                  <ArrowRight size={18} className="text-muted shrink-0" />
                </Link>
              </li>
            ))}
          </ol>
          <Link
            href="/curriculum"
            className="inline-flex items-center gap-2 mt-4 font-display font-bold text-pyblue hover:underline"
          >
            See the whole path <ArrowRight size={17} />
          </Link>
        </div>
        <div className="lg:col-span-2 pixel-panel p-4 flex flex-col min-w-0">
          <p className="font-pixel text-[11px] text-muted tracking-wider px-1">
            MEANWHILE, IN THE TERMINAL…
          </p>
          <div className="flex-1 min-w-0 grid place-items-center py-2 overflow-hidden">
            <TerminalMotif />
          </div>
          <p className="text-xs text-muted px-1">
            The little snake is <code className="font-mono">ascii.rest</code> —
            it only plays while on screen, and holds still if you prefer
            reduced motion.
          </p>
        </div>
      </section>
      <HomeReveal />
    </div>
  );
}
