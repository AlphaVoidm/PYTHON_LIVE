"use client";

import { useCallback, useEffect, useState } from "react";

const KEY = "python-live-profile-v1";
const EVENT = "python-live-profile-changed";

export interface ProfileState {
  /** Display name ("" = unset, UI shows "Traveler"). */
  name: string;
  /** Skin tone index 0..3 (public/assets/creator/base-{n}.webp). */
  skin: number;
  /** Hair style index 0..5 (public/assets/creator/hair-{n}.webp). */
  hair: number;
}

export const SKIN_TONES = [
  { name: "Light", hex: "#F8CEA5" },
  { name: "Warm", hex: "#E8B78A" },
  { name: "Tan", hex: "#C78A5A" },
  { name: "Deep", hex: "#96603C" },
] as const;

export const HAIR_STYLES = ["Ink", "Cocoa", "Honey", "Auburn", "Violet", "Teal"] as const;

const DEFAULTS: ProfileState = { name: "", skin: 0, hair: 0 };

function clampSkin(n: unknown): number {
  return typeof n === "number" && n >= 0 && n < SKIN_TONES.length ? Math.floor(n) : 0;
}

function clampHair(n: unknown): number {
  return typeof n === "number" && n >= 0 && n < HAIR_STYLES.length ? Math.floor(n) : 0;
}

function read(): ProfileState {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return { ...DEFAULTS };
    const parsed = JSON.parse(raw) as Partial<ProfileState>;
    return {
      name: typeof parsed.name === "string" ? parsed.name.slice(0, 20) : "",
      skin: clampSkin(parsed.skin),
      hair: clampHair(parsed.hair),
    };
  } catch {
    return { ...DEFAULTS };
  }
}

function write(state: ProfileState) {
  try {
    localStorage.setItem(KEY, JSON.stringify(state));
  } catch {
    // storage unavailable (private mode etc.) — profile simply won't persist
  }
  window.dispatchEvent(new Event(EVENT));
}

/** Local character profile (slice scope: this device only, no accounts). */
export function useProfile() {
  const [state, setState] = useState<ProfileState>({ ...DEFAULTS });

  useEffect(() => {
    setState(read());
    const onChange = () => setState(read());
    window.addEventListener(EVENT, onChange);
    window.addEventListener("storage", onChange);
    return () => {
      window.removeEventListener(EVENT, onChange);
      window.removeEventListener("storage", onChange);
    };
  }, []);

  const setName = useCallback((name: string) => {
    write({ ...read(), name: name.slice(0, 20) });
  }, []);

  const setSkin = useCallback((skin: number) => {
    write({ ...read(), skin: clampSkin(skin) });
  }, []);

  const setHair = useCallback((hair: number) => {
    write({ ...read(), hair: clampHair(hair) });
  }, []);

  return { ...state, setName, setSkin, setHair };
}
