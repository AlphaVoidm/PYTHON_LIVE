/**
 * Painted-plate pixel scenes (round 8 rebuild).
 *
 * Rule learned from user reviews: scenery is always a painted plate
 * (generated master -> pixel-finish), never hand-drawn rect bands.
 * Sprites sit ON the painted ground, inset crop-safe from every edge.
 *   - PixelLandscape: home hero / lesson banner plate (960x240 viewBox).
 *   - PixelSidebarScene: rail footer plate (300x200 viewBox).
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
      <image href="/assets/bundle/landscape-plate.png" x={0} y={0} width={960} height={240} preserveAspectRatio="xMidYMid slice" />
      {/* explorer: generated pixel sprite (agent-sprite-forge pilot), standing on the painted path */}
      <image href="/sprites/explorer.png" x={185} y={160} width={46} height={72} style={{ imageRendering: "pixelated" }} />
      {/* bundle pine tree sprite (left foreground, inset from edge) */}
      <image href="/assets/bundle/pine-tree.png" x={104} y={150} width={44} height={62} style={{ imageRendering: "pixelated" }} />
      {/* bundle lit torch sprite (right foreground, inset from edge) */}
      <image href="/assets/bundle/lit-torch.png" x={802} y={168} width={24} height={44} style={{ imageRendering: "pixelated" }} />
    </svg>
  );
}

export function PixelSidebarScene({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 300 200"
      className={className}
      aria-hidden="true"
      preserveAspectRatio="xMidYMid slice"
    >
      {/* painted plate: castle hill, meadow, path, trees, crescent moon */}
      <image href="/assets/bundle/sidebar-plate.png" x={0} y={0} width={300} height={200} preserveAspectRatio="xMidYMid slice" />
      {/* explorer: generated pixel sprite, on the painted path */}
      <image href="/sprites/explorer.png" x={96} y={108} width={50} height={78} style={{ imageRendering: "pixelated" }} />
      {/* generated portal sprite in the right-hand clearing */}
      <image href="/assets/bundle/purple-portal.png" x={208} y={84} width={78} height={80} style={{ imageRendering: "pixelated" }} />
      {/* bundle treasure chest at the portal's base */}
      <image href="/assets/bundle/treasure-chest.png" x={240} y={154} width={44} height={43} style={{ imageRendering: "pixelated" }} />
    </svg>
  );
}
