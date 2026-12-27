"use client";

import { useEffect } from "react";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";

/**
 * Restrained entrance animation (gsap-react discipline applied via
 * cleanup): sections marked [data-reveal] fade/rise once. Skipped
 * entirely under reduced motion; content is visible by default in
 * no-JS/failure cases because we animate *from* only after mounting.
 */
export default function HomeReveal() {
  useEffect(() => {
    if (document.documentElement.dataset.motion === "reduced") return;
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
    return () => ctx.revert();
  }, []);
  return null;
}
