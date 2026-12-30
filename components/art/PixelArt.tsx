/**
 * Painted-plate pixel scenes (round 8 rebuild).
 *
 * Rule learned from user reviews: scenery is always a painted plate
 * (generated master -> pixel-finish), never hand-drawn rect bands.
 * Sprites sit ON the painted ground, inset crop-safe from every edge.
 *   - PixelLandscape: home hero / lesson banner plate (960x240 viewBox).
 *   - PixelSidebarScene: rail footer, layered HTML over the painted plate.
 * The old hand-drawn SVG characters (PixelWizard/Avatar/Computer/Dino)
 * were deleted in round 8 — generated sprites and bundle art replaced them.
 */

export function PixelLandscape({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 960 240"
      className={className}
      role="img"
      aria-label="Painted pixel-art night valley: a castle on the left hill, a winding path with a tiny explorer, a big pine, a lit torch and a moon over purple hills."
      preserveAspectRatio="xMidYMid slice"
    >
      {/* painted plate: sky, castle, path, moon, hills, grass — smooth scaling, no pixelation */}
      <image href="/assets/bundle/landscape-plate.webp" x={0} y={0} width={960} height={240} preserveAspectRatio="xMidYMid slice" />
      {/* explorer: generated pixel sprite (agent-sprite-forge pilot), standing on the painted path */}
      <image href="/sprites/explorer.webp" x={185} y={160} width={46} height={72} style={{ imageRendering: "pixelated" }} />
      {/* bundle pine tree sprite (left foreground, inset from edge) */}
      <image href="/assets/bundle/pine-tree.webp" x={104} y={150} width={44} height={62} style={{ imageRendering: "pixelated" }} />
      {/* bundle lit torch sprite (right foreground, inset from edge) */}
      <image href="/assets/bundle/lit-torch.webp" x={803} y={166} width={26} height={48} style={{ imageRendering: "pixelated" }} />
    </svg>
  );
}

export function PixelSidebarScene({ className }: { className?: string }) {
  // Layered HTML (plate + sprites), NOT svg-slice: the wrapper's aspect ratio
  // is locked to the plate's, so the scene can never crop at any container
  // width/height (round 11 — svg slice cropped in some browser sizes).
  const px = { imageRendering: "pixelated" } as const;
  return (
    <div
      className={`relative aspect-[300/200] w-full overflow-hidden ${className ?? ""}`}
      aria-hidden="true"
    >
      <img
        src="/assets/bundle/sidebar-plate.webp"
        alt=""
        className="absolute inset-0 block h-full w-full"
      />
      <img
        src="/sprites/explorer.webp"
        alt=""
        className="absolute h-auto"
        style={{ ...px, left: "33.3%", top: "55%", width: "16%" }}
      />
      <img
        src="/assets/bundle/purple-portal.webp"
        alt=""
        className="absolute h-auto"
        style={{ ...px, left: "68.7%", top: "40%", width: "24.7%" }}
      />
      <img
        src="/assets/bundle/treasure-chest.webp"
        alt=""
        className="absolute h-auto"
        style={{ ...px, left: "82.7%", top: "75%", width: "13.3%" }}
      />
      <img
        src="/assets/concept/lantern.webp"
        alt=""
        className="absolute h-auto"
        style={{ ...px, left: "53.3%", top: "69%", width: "6.7%" }}
      />
    </div>
  );
}
