/**
 * Hand-authored pixel-art scenes (SVG rects, crispEdges, integer units).
 * Original art in the spirit of the supplied reference dashboard:
 * a wide night landscape (moon, castle, tree, torch, tiny explorer),
 * reused as the lesson banner backdrop, home strip and rail footer.
 */

export function PixelLandscape({ className }: { className?: string }) {
  const stars: [number, number][] = [
    [60, 30], [150, 58], [230, 24], [330, 70], [420, 36], [520, 62],
    [610, 28], [700, 54], [790, 34], [880, 66], [940, 26], [110, 96],
    [270, 88], [560, 92], [840, 98], [660, 88],
  ];
  return (
    <svg
      viewBox="0 0 960 240"
      className={className}
      role="img"
      aria-label="Pixel-art night landscape: a moon and stars over hills, a distant castle, a twisted tree, a burning torch, a winding path, and a tiny explorer with a red cap."
      shapeRendering="crispEdges"
      preserveAspectRatio="xMidYMid slice"
    >
      {/* stepped night sky */}
      <rect x="0" y="0" width="960" height="240" fill="#1b1136" />
      <rect x="0" y="0" width="960" height="64" fill="#241847" />
      <rect x="0" y="52" width="960" height="40" fill="#2e1f5c" />
      <rect x="0" y="84" width="960" height="34" fill="#3a2a6e" />
      {stars.map(([x, y], i) => (
        <rect key={i} x={x} y={y} width="5" height="5" fill="#cfe0ff" opacity={i % 3 === 0 ? 0.55 : 0.9} />
      ))}
      {/* pixel moon */}
      <g fill="#f4e9c8">
        <rect x="800" y="22" width="44" height="44" />
        <rect x="794" y="32" width="56" height="24" />
        <rect x="806" y="16" width="32" height="56" />
      </g>
      <rect x="812" y="34" width="8" height="8" fill="#e2d3a2" />
      <rect x="828" y="48" width="6" height="6" fill="#e2d3a2" />
      {/* far hills */}
      <path d="M0 150 L140 118 L300 142 L470 112 L640 140 L960 120 L960 240 L0 240 Z" fill="#2c2154" />
      {/* castle silhouette on far hill */}
      <g fill="#19102e">
        <rect x="392" y="78" width="14" height="44" />
        <rect x="392" y="70" width="14" height="10" />
        <rect x="420" y="84" width="12" height="38" />
        <rect x="406" y="92" width="16" height="30" />
        <rect x="388" y="60" width="6" height="12" />
        <rect x="418" y="74" width="6" height="12" />
      </g>
      <rect x="396" y="86" width="4" height="7" fill="#ffd43b" />
      <rect x="424" y="94" width="4" height="6" fill="#ffd43b" />
      {/* near ground + winding path */}
      <path d="M0 176 L960 164 L960 240 L0 240 Z" fill="#241947" />
      <path d="M430 240 L470 196 L505 178 L540 164 L560 164 L528 182 L500 202 L478 240 Z" fill="#4a3a2a" />
      <path d="M438 240 L474 200 L508 180 L536 166 L548 166 L520 184 L492 206 L462 240 Z" fill="#6b543a" />
      {/* twisted tree (right) */}
      <g fill="#150d28">
        <rect x="742" y="118" width="14" height="62" />
        <rect x="730" y="104" width="38" height="16" />
        <rect x="736" y="92" width="26" height="14" />
        <rect x="716" y="98" width="22" height="10" />
        <rect x="762" y="98" width="24" height="10" />
        <rect x="722" y="84" width="16" height="16" />
        <rect x="766" y="86" width="18" height="14" />
      </g>
      <rect x="746" y="126" width="5" height="5" fill="#ffd43b" />
      {/* small tree + bushes (left) */}
      <rect x="124" y="140" width="10" height="40" fill="#150d28" />
      <rect x="106" y="118" width="46" height="26" fill="#1d5c3a" />
      <rect x="114" y="108" width="30" height="14" fill="#2a7a4c" />
      <rect x="56" y="168" width="34" height="14" fill="#1d5c3a" />
      <rect x="880" y="170" width="40" height="14" fill="#1d5c3a" />
      <rect x="300" y="182" width="28" height="10" fill="#174a2e" />
      {/* torch with flickering flame (the light cause) */}
      <rect x="636" y="150" width="6" height="34" fill="#4a3826" />
      <g className="animate-flame">
        <rect x="632" y="132" width="14" height="18" fill="#ff9f5a" />
        <rect x="635" y="126" width="8" height="10" fill="#ffd43b" />
        <rect x="637" y="138" width="4" height="6" fill="#fff3bf" />
      </g>
      <rect x="626" y="168" width="26" height="16" fill="#ffd43b" opacity="0.12" />
      {/* tiny explorer with red cap on the path */}
      <g>
        <rect x="492" y="172" width="12" height="7" fill="#d64541" />
        <rect x="490" y="179" width="16" height="4" fill="#d64541" />
        <rect x="492" y="183" width="12" height="11" fill="#f2c79b" />
        <rect x="490" y="194" width="16" height="14" fill="#3b6ea5" />
        <rect x="492" y="208" width="6" height="12" fill="#2b2118" />
        <rect x="500" y="208" width="6" height="12" fill="#2b2118" />
        <rect x="506" y="196" width="10" height="4" fill="#8a6a42" />
      </g>
      {/* grass tufts */}
      {[40, 180, 260, 360, 580, 700, 830, 910].map((x) => (
        <g key={x} fill="#2a7a4c">
          <rect x={x} y="196" width="4" height="10" />
          <rect x={x + 7} y="200" width="4" height="8" />
          <rect x={x + 14} y="195" width="4" height="11" />
        </g>
      ))}
    </svg>
  );
}

/** Pixel wizard mascot for the Quick Check card (decorative). */
export function PixelWizard({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 120 160"
      className={className}
      aria-hidden="true"
      shapeRendering="crispEdges"
    >
      {/* robe */}
      <rect x="34" y="84" width="52" height="68" fill="#2f4b9e" />
      <rect x="28" y="140" width="64" height="12" fill="#243a7d" />
      <rect x="52" y="96" width="16" height="44" fill="#8a5a2b" />
      <rect x="58" y="104" width="4" height="10" fill="#ffd43b" />
      {/* head + beard */}
      <rect x="44" y="52" width="32" height="30" fill="#f2c79b" />
      <rect x="42" y="74" width="36" height="34" fill="#e9eef8" />
      <rect x="48" y="100" width="24" height="12" fill="#e9eef8" />
      <rect x="52" y="62" width="5" height="5" fill="#1b1136" />
      <rect x="64" y="62" width="5" height="5" fill="#1b1136" />
      <rect x="56" y="70" width="8" height="4" fill="#b3552e" />
      {/* tall hat */}
      <rect x="40" y="44" width="40" height="10" fill="#5b3ea8" />
      <rect x="46" y="20" width="28" height="26" fill="#6d4fc2" />
      <rect x="52" y="6" width="16" height="16" fill="#6d4fc2" />
      <rect x="64" y="2" width="8" height="8" fill="#6d4fc2" />
      <rect x="46" y="38" width="28" height="6" fill="#ffd43b" />
      {/* staff */}
      <rect x="88" y="66" width="5" height="86" fill="#8a5a2b" />
      <rect x="84" y="52" width="13" height="13" fill="#ffd43b" />
      <rect x="88" y="48" width="5" height="6" fill="#ffd43b" />
      {/* arms */}
      <rect x="26" y="92" width="10" height="26" fill="#2f4b9e" />
      <rect x="84" y="92" width="10" height="22" fill="#2f4b9e" />
    </svg>
  );
}
