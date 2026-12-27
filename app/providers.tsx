"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useRef,
  useState,
  type ReactNode,
} from "react";

type Theme = "night" | "day";
type MotionPref = "full" | "reduced";

interface ThemeMotionCtx {
  theme: Theme;
  motion: MotionPref;
  toggleTheme: () => void;
  toggleMotion: () => void;
}

const Ctx = createContext<ThemeMotionCtx>({
  theme: "night",
  motion: "full",
  toggleTheme: () => {},
  toggleMotion: () => {},
});

export const useThemeMotion = () => useContext(Ctx);

const THEME_KEY = "python-live-theme";
const MOTION_KEY = "python-live-motion";

export default function Providers({ children }: { children: ReactNode }) {
  const [theme, setTheme] = useState<Theme>("night");
  const [motion, setMotion] = useState<MotionPref>("full");
  const lenisRef = useRef<{ destroy: () => void } | null>(null);

  // Initialise from storage / media queries (client-only concerns).
  useEffect(() => {
    try {
      const t = localStorage.getItem(THEME_KEY);
      if (t === "day" || t === "night") setTheme(t);
      const m = localStorage.getItem(MOTION_KEY);
      if (m === "reduced" || m === "full") setMotion(m);
      else if (window.matchMedia("(prefers-reduced-motion: reduce)").matches)
        setMotion("reduced");
    } catch {
      /* storage unavailable — defaults stand */
    }
  }, []);

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.theme = theme === "day" ? "light" : "night";
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch {}
  }, [theme]);

  useEffect(() => {
    const root = document.documentElement;
    root.dataset.motion = motion;
    try {
      localStorage.setItem(MOTION_KEY, motion);
    } catch {}
  }, [motion]);

  // Lenis smooth scrolling on a plain rAF loop, only in full-motion mode. (No GSAP in the root bundle.)
  useEffect(() => {
    if (motion !== "full") return;
    let rafId = 0;
    let cancelled = false;
    (async () => {
      const { default: Lenis } = await import("lenis");
      if (cancelled) return;
      const lenis = new Lenis({ duration: 1.05, smoothWheel: true });
      lenisRef.current = lenis;
      const loop = (time: number) => {
        lenis.raf(time);
        rafId = requestAnimationFrame(loop);
      };
      rafId = requestAnimationFrame(loop);
    })();
    return () => {
      cancelled = true;
      cancelAnimationFrame(rafId);
      lenisRef.current?.destroy();
      lenisRef.current = null;
    };
  }, [motion]);

  const toggleTheme = useCallback(
    () => setTheme((t) => (t === "night" ? "day" : "night")),
    [],
  );
  const toggleMotion = useCallback(
    () => setMotion((m) => (m === "full" ? "reduced" : "full")),
    [],
  );

  return (
    <Ctx.Provider value={{ theme, motion, toggleTheme, toggleMotion }}>
      {children}
    </Ctx.Provider>
  );
}
