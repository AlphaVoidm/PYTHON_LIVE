"use client";

import { useEffect } from "react";

/**
 * Restrained entrance animation (gsap-react discipline applied via cleanup):
 * sections marked [data-reveal] fade/rise once. Skipped entirely under reduced
 * motion; content is visible by default in no-JS/failure cases because we
 * animate *from* only after mounting.
 *
 * gsap + ScrollTrigger (~50 KB gzipped) are imported *inside* the effect, not at
 * module scope: the page paints and hydrates without them, and the animation
 * library arrives in a separate chunk only when motion is allowed.
 */
export default function HomeReveal() {
  useEffect(() => {
    if (document.documentElement.dataset.motion === "reduced") return;

    let cancelled = false;
    let revert: (() => void) | undefined;

    void (async () => {
      try {
        const [{ default: gsap }, { ScrollTrigger }] = await Promise.all([
          import("gsap"),
          import("gsap/ScrollTrigger"),
        ]);
        if (cancelled) return;
        gsap.registerPlugin(ScrollTrigger);
        const ctx = gsap.context(() => {
          gsap.utils.toArray<HTMLElement>("[data-reveal]").forEach((el) => {
            gsap.fromTo(
              el,
              { y: 18, opacity: 0 },
              {
                y: 0,
                opacity: 1,
                duration: 0.55,
                ease: "power2.out",
                scrollTrigger: { trigger: el, start: "top 88%", once: true },
              },
            );
          });
        });
        if (cancelled) {
          ctx.revert();
          return;
        }
        revert = () => ctx.revert();
      } catch {
        // Animation is decoration: if the chunk fails to load, the page stays as-is.
      }
    })();

    return () => {
      cancelled = true;
      revert?.();
    };
  }, []);
  return null;
}
