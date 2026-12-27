/**
 * Hand-authored pixel workshop scene (SVG rects, crisp edges).
 * Layered planes per design direction §10: back wall + window,
 * shelf, desk bench, lamp (real light cause), monitor, plant, snake mascot.
 * One art pixel = one SVG unit at integer scale; no smoothing.
 */
export default function PixelWorkshop({ className }: { className?: string }) {
  const books = [
    { x: 44, c: "#3776ab", h: 34 },
    { x: 58, c: "#ffd43b", h: 28 },
    { x: 70, c: "#58d68d", h: 38 },
    { x: 84, c: "#9b8cf2", h: 30 },
    { x: 98, c: "#ff9f5a", h: 36 },
  ];
  return (
    <svg
      viewBox="0 0 640 360"
      className={className}
      role="img"
      aria-label="Pixel-art scene of a cosy night workshop: a desk with a glowing monitor and lamp, bookshelves, a window with the moon, a plant, and a small green snake mascot."
      shapeRendering="crispEdges"
      preserveAspectRatio="xMidYMid slice"
    >
      {/* back wall + sky window */}
      <rect x="0" y="0" width="640" height="360" fill="#1b1136" />
      <rect x="0" y="0" width="640" height="252" fill="#2b2150" />
      <rect x="432" y="28" width="168" height="128" fill="#150d28" stroke="#57468f" strokeWidth="4" />
      <rect x="508" y="28" width="6" height="128" fill="#57468f" />
      <rect x="432" y="88" width="168" height="6" fill="#57468f" />
      <rect x="556" y="48" width="18" height="18" fill="#f4e9c8" />
      <rect x="562" y="48" width="6" height="6" fill="#e2d3a2" />
      <rect x="456" y="52" width="6" height="6" fill="#cfe0ff" />
      <rect x="484" y="70" width="6" height="6" fill="#cfe0ff" />
      <rect x="472" y="116" width="6" height="6" fill="#cfe0ff" />
      <rect x="534" y="126" width="6" height="6" fill="#cfe0ff" />
      {/* shelf with books */}
      <rect x="36" y="128" width="150" height="8" fill="#3a2c1c" />
      {books.map((b) => (
        <rect key={b.x} x={b.x} y={128 - b.h} width="10" height={b.h} fill={b.c} />
      ))}
      <rect x="44" y="122" width="10" height="4" fill="#e9eef8" />
      <rect x="120" y="92" width="34" height="36" fill="none" stroke="#57468f" strokeWidth="3" />
      <rect x="126" y="98" width="22" height="4" fill="#ffd43b" />
      <rect x="126" y="106" width="16" height="4" fill="#5ea9e6" />
      {/* wall clock */}
      <rect x="300" y="44" width="44" height="44" fill="#150d28" stroke="#57468f" strokeWidth="4" />
      <rect x="320" y="58" width="4" height="14" fill="#ffd43b" />
      <rect x="320" y="68" width="12" height="4" fill="#ffd43b" />
      {/* floor */}
      <rect x="0" y="252" width="640" height="108" fill="#1e1738" />
      <rect x="0" y="252" width="640" height="6" fill="#3a2d68" />
      {/* desk */}
      <rect x="88" y="210" width="400" height="14" fill="#4a3826" />
      <rect x="104" y="224" width="12" height="62" fill="#3a2c1c" />
      <rect x="456" y="224" width="12" height="62" fill="#3a2c1c" />
      {/* monitor with code */}
      <rect x="216" y="118" width="168" height="92" fill="#150d28" stroke="#57468f" strokeWidth="4" />
      <rect x="228" y="130" width="52" height="8" fill="#ffd43b" />
      <rect x="228" y="146" width="96" height="8" fill="#5ea9e6" />
      <rect x="228" y="162" width="72" height="8" fill="#58d68d" />
      <rect x="228" y="178" width="112" height="8" fill="#9b8cf2" />
      <rect x="292" y="210" width="16" height="10" fill="#57468f" />
      <rect x="268" y="220" width="64" height="6" fill="#57468f" />
      {/* lamp + stepped glow (the light cause) */}
      <g className="animate-lamp">
        <rect x="398" y="150" width="46" height="34" fill="#ffd43b" opacity="0.14" />
        <rect x="406" y="158" width="30" height="18" fill="#ffd43b" opacity="0.2" />
      </g>
      <rect x="416" y="168" width="10" height="26" fill="#ffd43b" />
      <rect x="404" y="194" width="34" height="16" fill="#c9a227" />
      <rect x="416" y="164" width="10" height="8" fill="#fff3bf" />
      {/* keyboard */}
      <rect x="228" y="232" width="144" height="16" fill="#3a2d68" stroke="#57468f" strokeWidth="2" />
      {[0, 1, 2, 3, 4, 5, 6, 7, 8].map((i) => (
        <rect key={i} x={236 + i * 15} y="238" width="9" height="4" fill="#5ea9e6" opacity="0.7" />
      ))}
      {/* plant */}
      <rect x="514" y="208" width="36" height="26" fill="#b3552e" />
      <rect x="514" y="202" width="36" height="8" fill="#8a3f20" />
      <rect x="528" y="170" width="8" height="34" fill="#3e9b5f" />
      <rect x="512" y="164" width="16" height="12" fill="#58d68d" />
      <rect x="540" y="176" width="16" height="12" fill="#58d68d" />
      <rect x="526" y="150" width="12" height="16" fill="#7ee2a8" />
      {/* snake mascot on desk (chunky v2): banded coil, big head, forked tongue */}
      <g>
        <rect x="146" y="202" width="48" height="8" fill="#2a7a4c" />
        <rect x="150" y="196" width="40" height="8" fill="#3fae6a" />
        <rect x="158" y="196" width="7" height="8" fill="#58d68d" />
        <rect x="172" y="196" width="7" height="8" fill="#58d68d" />
        <rect x="176" y="186" width="16" height="12" fill="#3fae6a" />
        <rect x="188" y="186" width="4" height="12" fill="#2a7a4c" />
        <rect x="184" y="184" width="20" height="4" fill="#f4e9c8" />
        <rect x="182" y="168" width="24" height="18" fill="#58d68d" />
        <rect x="182" y="168" width="24" height="5" fill="#7ee2a8" />
        <rect x="188" y="174" width="5" height="6" fill="#150d28" />
        <rect x="189" y="175" width="2" height="2" fill="#ffffff" />
        <rect x="202" y="178" width="3" height="3" fill="#150d28" />
        <rect x="204" y="184" width="9" height="3" fill="#ff7a7a" />
        <rect x="212" y="181" width="3" height="3" fill="#ff7a7a" />
        <rect x="212" y="187" width="3" height="3" fill="#ff7a7a" />
      </g>
      {/* rug */}
      <rect x="140" y="306" width="360" height="28" fill="#2b2150" />
      <rect x="156" y="314" width="328" height="4" fill="#57468f" />
      <rect x="156" y="322" width="328" height="4" fill="#57468f" />
    </svg>
  );
}
