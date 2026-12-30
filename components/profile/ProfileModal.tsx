"use client";

import { useEffect } from "react";
import { createPortal } from "react-dom";
import { X } from "lucide-react";
import { HAIR_STYLES, SKIN_TONES, useProfile } from "@/lib/profile";
import { rankFor, useProgress } from "@/lib/progress";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import CharacterAvatar from "./CharacterAvatar";

/**
 * Character profile modal: live paper-doll preview, name, skin tone and
 * hair choices (saved immediately to this device), plus the honest
 * progress numbers (level / XP / streak) from the progress store.
 */
export default function ProfileModal({ onClose }: { onClose: () => void }) {
  const profile = useProfile();
  const { completed, streak } = useProgress();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  return createPortal(
    <div
      className="fixed inset-0 z-[70] flex items-center justify-center p-4"
      role="dialog"
      aria-modal="true"
      aria-label="Your character profile"
    >
      <button
        type="button"
        aria-label="Close profile"
        onClick={onClose}
        className="absolute inset-0 cursor-default bg-black/70"
      />
      <div className="pixel-panel relative max-h-[92vh] w-full max-w-sm overflow-y-auto p-5">
        <div className="flex items-center justify-between">
          <h2 className="font-pixel text-[13px] tracking-wider text-accent">
            YOUR CHARACTER
          </h2>
          <button
            type="button"
            aria-label="Close"
            onClick={onClose}
            className="pixel-press grid min-h-9 min-w-9 cursor-pointer place-items-center border-2 border-line bg-surface2"
          >
            <X size={16} />
          </button>
        </div>

        <div className="pixel-inset mt-4 grid h-48 place-items-center bg-surface2">
          <CharacterAvatar
            skin={profile.skin}
            hair={profile.hair}
            className="aspect-[169/342] h-44"
          />
        </div>

        <div className="mt-4">
          <label
            htmlFor="profile-name"
            className="font-pixel text-[10px] tracking-wider text-muted"
          >
            NAME
          </label>
          <input
            id="profile-name"
            type="text"
            value={profile.name}
            maxLength={20}
            placeholder="Traveler"
            onChange={(e) => profile.setName(e.target.value)}
            className="mt-1.5 w-full border-2 border-line bg-surface2 px-3 py-2 font-display text-[15px] font-semibold text-white placeholder:text-muted focus:border-accent focus:outline-none"
          />
        </div>

        <div className="mt-4">
          <p className="font-pixel text-[10px] tracking-wider text-muted">SKIN TONE</p>
          <div className="mt-2 flex gap-2">
            {SKIN_TONES.map((tone, i) => (
              <button
                key={tone.name}
                type="button"
                title={tone.name}
                aria-label={`Skin tone ${tone.name}`}
                aria-pressed={profile.skin === i}
                onClick={() => profile.setSkin(i)}
                className={cn(
                  "pixel-press grid h-11 w-11 cursor-pointer place-items-center border-2 bg-surface2",
                  profile.skin === i ? "border-accent" : "border-line",
                )}
              >
                <span
                  aria-hidden
                  className="block h-6 w-6 border border-black/40"
                  style={{ backgroundColor: tone.hex }}
                />
              </button>
            ))}
          </div>
        </div>

        <div className="mt-4">
          <p className="flex items-center gap-1.5 font-pixel text-[10px] tracking-wider text-muted">
            <img
              src="/assets/concept/hairbrush.webp"
              alt=""
              className="h-4 w-auto"
              style={{ imageRendering: "pixelated" }}
            />
            HAIR
          </p>
          <div className="mt-2 grid grid-cols-6 gap-2">
            {HAIR_STYLES.map((style, i) => (
              <button
                key={style}
                type="button"
                title={style}
                aria-label={`Hair ${style}`}
                aria-pressed={profile.hair === i}
                onClick={() => profile.setHair(i)}
                className={cn(
                  "pixel-press relative aspect-square cursor-pointer overflow-hidden border-2 bg-surface2",
                  profile.hair === i ? "border-accent" : "border-line",
                )}
              >
                <img
                  src={`/assets/creator/hair-${i}.webp`}
                  alt=""
                  className="absolute left-1/2 top-[3px] h-[76px] w-auto -translate-x-1/2"
                  style={{ imageRendering: "pixelated" }}
                />
              </button>
            ))}
          </div>
        </div>

        <div className="mt-5 grid grid-cols-3 gap-2">
          <div className="pixel-inset bg-surface2 px-2 py-2 text-center">
            <p className="font-display text-[15px] font-bold leading-none">
              Lv {completed.length + 1}
            </p>
            <p className="mt-1 font-pixel text-[8px] tracking-wider text-muted">
              {rankFor(completed.length).toUpperCase()}
            </p>
          </div>
          <div className="pixel-inset bg-surface2 px-2 py-2 text-center">
            <p className="flex items-center justify-center gap-1 font-display text-[15px] font-bold leading-none">
              <img
                src="/assets/concept/gem.webp"
                alt=""
                className="h-4 w-auto"
                style={{ imageRendering: "pixelated" }}
              />
              {completed.length * 100} XP
            </p>
            <p className="mt-1 font-pixel text-[8px] tracking-wider text-muted">
              {`${completed.length}/3 LESSONS`.toUpperCase()}
            </p>
          </div>
          <div className="pixel-inset bg-surface2 px-2 py-2 text-center">
            <p className="flex items-center justify-center gap-1 font-display text-[15px] font-bold leading-none">
              <img
                src="/assets/bundle/flame-streak.webp"
                alt=""
                className="h-4 w-auto"
                style={{ imageRendering: "pixelated" }}
              />
              {streak}
            </p>
            <p className="mt-1 font-pixel text-[8px] tracking-wider text-muted">
              DAY STREAK
            </p>
          </div>
        </div>

        <div className="mt-5 flex items-center justify-between gap-3">
          <p className="text-[11px] leading-snug text-muted">
            Saved automatically on
            <br />
            this device.
          </p>
          <Button type="button" variant="primary" size="sm" onClick={onClose}>
            Done
          </Button>
        </div>
      </div>
    </div>,
    document.body,
  );
}
