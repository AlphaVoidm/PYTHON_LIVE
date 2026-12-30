"use client";

import { useProfile } from "@/lib/profile";

/**
 * Paper-doll character avatar: skin-tone body layer + hair layer
 * (public/assets/creator/), stacked on one 169x342 canvas so the
 * layers register exactly. Pass explicit skin/hair to preview choices
 * before saving logic applies; otherwise follows the saved profile.
 */
export default function CharacterAvatar({
  className = "",
  skin,
  hair,
}: {
  className?: string;
  skin?: number;
  hair?: number;
}) {
  const profile = useProfile();
  const s = skin ?? profile.skin;
  const h = hair ?? profile.hair;
  return (
    <span className={`relative inline-block shrink-0 ${className}`} aria-hidden="true">
      <img
        src={`/assets/creator/base-${s}.webp`}
        alt=""
        className="absolute inset-0 h-full w-full object-contain"
        style={{ imageRendering: "pixelated" }}
      />
      <img
        src={`/assets/creator/hair-${h}.webp`}
        alt=""
        className="absolute inset-0 h-full w-full object-contain"
        style={{ imageRendering: "pixelated" }}
      />
    </span>
  );
}
