/**
 * Hand-authored pixel-art scenes (SVG rects, crispEdges, integer units).
 * Original art in the spirit of the supplied reference dashboard:
 * a wide night landscape (moon, castle, tree, torch, tiny explorer),
 * reused as the lesson banner backdrop, home strip and rail footer.
 */

export function PixelLandscape({ className }: { className?: string }) {
  const stars: [number, number, number][] = [
    [60, 30, 5], [150, 58, 4], [230, 24, 5], [330, 70, 4], [420, 36, 5], [520, 62, 4],
    [610, 28, 5], [700, 54, 4], [790, 34, 4], [880, 66, 5], [940, 26, 4], [110, 96, 4],
    [270, 88, 4], [560, 92, 4], [840, 98, 4], [660, 88, 4], [40, 120, 3], [920, 120, 3],
  ];
  return (
    <svg
      viewBox="0 0 960 240"
      className={className}
      role="img"
      aria-label="Pixel-art night landscape: a moon and stars over layered hills, a small castle on the left hill, a winding path with a tiny explorer, a big tree and a burning torch on the right."
      shapeRendering="crispEdges"
      preserveAspectRatio="xMidYMid slice"
    >
      {/* night sky: close-valued stepped bands (soft, not stripy) */}
      <rect x="0" y="0" width="960" height="240" fill="#1a1236" />
      <rect x="0" y="0" width="960" height="78" fill="#1f1742" />
      <rect x="0" y="66" width="960" height="52" fill="#271c52" />
      <rect x="0" y="106" width="960" height="40" fill="#2f2263" />
      {stars.map(([x, y, sz], i) => (
        <rect key={i} x={x} y={y} width={sz} height={sz} fill="#cfe0ff" opacity={i % 3 === 0 ? 0.5 : 0.9} />
      ))}
      {/* pixel clouds drifting near the moon */}
      <g fill="#3a2a6e">
        <rect x="700" y="46" width="64" height="10" />
        <rect x="712" y="38" width="36" height="10" />
        <rect x="560" y="72" width="52" height="9" />
        <rect x="572" y="65" width="28" height="9" />
      </g>
      {/* pixel moon */}
      <g fill="#f4e9c8">
        <rect x="836" y="20" width="46" height="46" />
        <rect x="830" y="30" width="58" height="26" />
        <rect x="842" y="14" width="34" height="58" />
      </g>
      <rect x="848" y="32" width="8" height="8" fill="#e2d3a2" />
      <rect x="864" y="46" width="6" height="6" fill="#e2d3a2" />
      {/* layered hills (stepped silhouettes) */}
      <path d="M0 158 L120 128 L260 146 L420 118 L580 142 L760 124 L960 140 L960 240 L0 240 Z" fill="#2c2154" />
      <path d="M0 182 L180 158 L360 176 L560 154 L760 176 L960 162 L960 240 L0 240 Z" fill="#211946" />
      <path d="M0 204 L960 192 L960 240 L0 240 Z" fill="#1a1236" />
      {/* castle on the left hill (clear of the lesson parchment) */}
      <g fill="#0f0a24">
        <rect x="138" y="92" width="16" height="56" />
        <rect x="135" y="84" width="22" height="10" />
        <rect x="138" y="84" width="4" height="5" fill="#2c2154" />
        <rect x="146" y="84" width="4" height="5" fill="#2c2154" />
        <rect x="158" y="102" width="30" height="46" />
        <rect x="161" y="94" width="24" height="10" />
        <rect x="192" y="98" width="15" height="50" />
        <rect x="189" y="90" width="21" height="10" />
        <rect x="173" y="126" width="11" height="22" fill="#05030f" />
        <rect x="176" y="121" width="5" height="6" fill="#05030f" />
      </g>
      <rect x="144" y="104" width="4" height="8" fill="#ffd43b" />
      <rect x="169" y="110" width="4" height="7" fill="#ffd43b" />
      <rect x="198" y="110" width="4" height="8" fill="#ffd43b" />
      <rect x="177" y="82" width="3" height="14" fill="#0f0a24" />
      <rect x="180" y="82" width="11" height="6" fill="#ff7a7a" />
      {/* winding path from castle gate to foreground */}
      <path d="M198 150 L234 164 L254 188 L268 240 L242 240 L234 198 L214 170 Z" fill="#4a3a2a" />
      <path d="M210 153 L238 166 L254 190 L264 240 L252 240 L242 200 L222 172 Z" fill="#6b543a" />
      {/* explorer on the path (left of parchment footprint) */}
      <g>
        <rect x="228" y="176" width="13" height="8" fill="#d64541" />
        <rect x="226" y="184" width="17" height="4" fill="#d64541" />
        <rect x="228" y="188" width="13" height="12" fill="#f2c79b" />
        <rect x="226" y="200" width="17" height="15" fill="#3b6ea5" />
        <rect x="228" y="215" width="6" height="13" fill="#2b2118" />
        <rect x="237" y="215" width="6" height="13" fill="#2b2118" />
        <rect x="243" y="202" width="11" height="4" fill="#8a6a42" />
      </g>
      {/* big tree (right): layered canopy clusters + highlights */}
      <g fill="#0d1f16">
        <rect x="796" y="118" width="11" height="72" />
        <path d="M796 150 L772 128 L778 122 L800 142 Z" fill="#0d1f16" />
        <path d="M807 146 L830 126 L836 132 L812 154 Z" fill="#0d1f16" />
        <rect x="756" y="98" width="92" height="18" />
        <rect x="764" y="82" width="76" height="18" />
        <rect x="778" y="66" width="48" height="18" />
        <rect x="790" y="56" width="24" height="12" />
      </g>
      <g fill="#1d5c3a">
        <rect x="764" y="82" width="76" height="6" />
        <rect x="778" y="66" width="48" height="5" />
        <rect x="790" y="56" width="24" height="4" />
        <rect x="770" y="98" width="18" height="5" />
        <rect x="816" y="96" width="22" height="5" />
      </g>
      <rect x="800" y="60" width="4" height="4" fill="#ffd43b" />
      <rect x="782" y="88" width="4" height="4" fill="#ffd43b" />
      {/* small stepped pine (far left foreground) */}
      <g fill="#123524">
        <rect x="52" y="150" width="8" height="30" fill="#150d28" />
        <rect x="36" y="138" width="40" height="12" />
        <rect x="42" y="126" width="28" height="12" />
        <rect x="49" y="114" width="14" height="12" />
      </g>
      <rect x="42" y="126" width="28" height="3" fill="#1d5c3a" />
      {/* torch at right edge */}
      <rect x="892" y="152" width="6" height="36" fill="#4a3826" />
      <g className="animate-flame">
        <rect x="888" y="134" width="14" height="18" fill="#ff9f5a" />
        <rect x="891" y="128" width="8" height="10" fill="#ffd43b" />
        <rect x="893" y="140" width="4" height="6" fill="#fff3bf" />
      </g>
      <rect x="882" y="170" width="26" height="18" fill="#ffd43b" opacity="0.1" />
      {/* bushes + grass tufts */}
      <rect x="300" y="196" width="30" height="11" fill="#174a2e" />
      <rect x="620" y="202" width="34" height="11" fill="#174a2e" />
      <rect x="70" y="206" width="26" height="10" fill="#174a2e" />
      {[40, 180, 360, 470, 580, 700, 830, 920].map((x) => (
        <g key={x} fill="#2a7a4c">
          <rect x={x} y="208" width="4" height="12" />
          <rect x={x + 7} y="212" width="4" height="9" />
          <rect x={x + 14} y="207" width="4" height="13" />
        </g>
      ))}
    </svg>
  );
}

/**
 * Pixel wizard (v2 — detailed, shaded). Tall starry hat with bent tip,
 * long strand-shaded beard, belted robe with fold stripes, orb staff.
 * Drawn on a 140x180 integer grid; shading via darker/lighter rects only.
 */
export function PixelWizard({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 140 180"
      className={className}
      aria-hidden="true"
      shapeRendering="crispEdges"
    >
      {/* staff (behind hand) */}
      <rect x="104" y="58" width="6" height="106" fill="#8a5a2b" />
      <rect x="104" y="58" width="2" height="106" fill="#6b4423" />
      <rect x="99" y="40" width="16" height="16" fill="#ffb020" />
      <rect x="102" y="36" width="10" height="20" fill="#ffb020" />
      <rect x="95" y="44" width="24" height="8" fill="#ffb020" />
      <rect x="103" y="44" width="8" height="8" fill="#ffe3a3" />
      <rect x="106" y="47" width="3" height="3" fill="#fff7e0" />
      {/* robe body */}
      <rect x="38" y="92" width="58" height="74" fill="#2f4b9e" />
      <rect x="38" y="92" width="58" height="10" fill="#3d63c4" />
      <rect x="60" y="92" width="14" height="74" fill="#3d63c4" />
      {/* fold stripes */}
      <rect x="46" y="112" width="5" height="46" fill="#233a7d" />
      <rect x="82" y="112" width="5" height="46" fill="#233a7d" />
      <rect x="67" y="124" width="4" height="34" fill="#233a7d" />
      {/* belt + buckle */}
      <rect x="38" y="118" width="58" height="9" fill="#8a5a2b" />
      <rect x="62" y="119" width="10" height="7" fill="#ffd43b" />
      <rect x="64" y="121" width="6" height="3" fill="#8a5a2b" />
      {/* hem + shoes */}
      <rect x="34" y="162" width="66" height="8" fill="#1d2c5e" />
      <rect x="44" y="170" width="16" height="7" fill="#5b3a24" />
      <rect x="74" y="170" width="16" height="7" fill="#5b3a24" />
      {/* sleeves + hands */}
      <rect x="26" y="98" width="14" height="34" fill="#2f4b9e" />
      <rect x="26" y="98" width="14" height="7" fill="#3d63c4" />
      <rect x="28" y="130" width="10" height="9" fill="#f2c79b" />
      <rect x="94" y="96" width="14" height="30" fill="#2f4b9e" />
      <rect x="94" y="96" width="14" height="7" fill="#3d63c4" />
      <rect x="98" y="124" width="10" height="9" fill="#f2c79b" />
      {/* stars on robe */}
      <g fill="#ffd43b">
        <rect x="50" y="136" width="3" height="9" />
        <rect x="47" y="139" width="9" height="3" />
        <rect x="80" y="146" width="3" height="9" />
        <rect x="77" y="149" width="9" height="3" />
      </g>
      {/* beard (strand-shaded, tapered) */}
      <rect x="46" y="76" width="44" height="16" fill="#e9eef8" />
      <rect x="48" y="92" width="40" height="18" fill="#e9eef8" />
      <rect x="52" y="110" width="32" height="16" fill="#dfe6f2" />
      <rect x="58" y="126" width="20" height="12" fill="#dfe6f2" />
      <rect x="62" y="138" width="12" height="9" fill="#e9eef8" />
      <g fill="#b9c4d8">
        <rect x="54" y="94" width="3" height="26" />
        <rect x="66" y="112" width="3" height="24" />
        <rect x="78" y="94" width="3" height="30" />
        <rect x="60" y="128" width="3" height="12" />
      </g>
      {/* face */}
      <rect x="50" y="54" width="36" height="26" fill="#f2c79b" />
      <rect x="50" y="54" width="36" height="6" fill="#eabd8f" />
      {/* bushy brows + eyes */}
      <rect x="54" y="62" width="10" height="4" fill="#e9eef8" />
      <rect x="72" y="62" width="10" height="4" fill="#e9eef8" />
      <rect x="56" y="68" width="6" height="6" fill="#1b1136" />
      <rect x="74" y="68" width="6" height="6" fill="#1b1136" />
      <rect x="57" y="69" width="2" height="2" fill="#ffffff" />
      <rect x="75" y="69" width="2" height="2" fill="#ffffff" />
      {/* nose + cheeks + smile peeking over beard */}
      <rect x="66" y="70" width="5" height="7" fill="#eabd8f" />
      <rect x="52" y="72" width="6" height="4" fill="#f0a38a" opacity="0.7" />
      <rect x="78" y="72" width="6" height="4" fill="#f0a38a" opacity="0.7" />
      <rect x="64" y="79" width="9" height="3" fill="#b3552e" />
      {/* tall hat: stepped crown bending right at the tip */}
      <rect x="42" y="48" width="52" height="9" fill="#4a2f8f" />
      <rect x="46" y="50" width="52" height="3" fill="#5b3ea8" />
      <rect x="50" y="24" width="36" height="26" fill="#6d4fc2" />
      <rect x="50" y="24" width="36" height="6" fill="#59389e" />
      <rect x="54" y="12" width="26" height="14" fill="#6d4fc2" />
      <rect x="62" y="4" width="18" height="10" fill="#59389e" />
      <rect x="76" y="0" width="12" height="8" fill="#6d4fc2" />
      <rect x="50" y="42" width="36" height="6" fill="#ffd43b" />
      {/* hat stars */}
      <g fill="#ffd43b">
        <rect x="58" y="28" width="3" height="9" />
        <rect x="55" y="31" width="9" height="3" />
        <rect x="72" y="16" width="3" height="8" />
        <rect x="69" y="19" width="9" height="3" />
      </g>
      <rect x="85" y="34" width="3" height="3" fill="#ffe3a3" />
    </svg>
  );
}

/** Tiny hero portrait for the level chip (32x32 integer grid). */
export function PixelAvatar({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true" shapeRendering="crispEdges">
      <rect x="0" y="0" width="32" height="32" fill="#2b2150" />
      <rect x="8" y="4" width="16" height="6" fill="#6b4423" />
      <rect x="6" y="8" width="20" height="14" fill="#f2c79b" />
      <rect x="6" y="8" width="20" height="4" fill="#6b4423" />
      <rect x="10" y="14" width="3" height="4" fill="#1b1136" />
      <rect x="19" y="14" width="3" height="4" fill="#1b1136" />
      <rect x="13" y="19" width="6" height="2" fill="#b3552e" />
      <rect x="5" y="23" width="22" height="9" fill="#7c5cd6" />
      <rect x="13" y="23" width="6" height="9" fill="#f2c79b" />
    </svg>
  );
}

/** Retro computer mascot for the Python console (green smiley screen). */
export function PixelComputer({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 170 130" className={className} aria-hidden="true" shapeRendering="crispEdges">
      {/* monitor body */}
      <rect x="18" y="14" width="104" height="80" fill="#4a3a6e" />
      <rect x="18" y="14" width="104" height="8" fill="#5d4a8a" />
      <rect x="18" y="86" width="104" height="8" fill="#241947" />
      {/* screen */}
      <rect x="30" y="26" width="80" height="56" fill="#0d2818" />
      <rect x="30" y="26" width="80" height="5" fill="#143d24" />
      {/* smiley face */}
      <g fill="#4ade80">
        <rect x="52" y="44" width="9" height="12" />
        <rect x="79" y="44" width="9" height="12" />
        <rect x="56" y="64" width="28" height="5" />
        <rect x="52" y="59" width="5" height="5" />
        <rect x="83" y="59" width="5" height="5" />
      </g>
      {/* cheeks */}
      <rect x="44" y="58" width="6" height="4" fill="#2f9e5f" />
      <rect x="90" y="58" width="6" height="4" fill="#2f9e5f" />
      {/* stand + keyboard */}
      <rect x="58" y="94" width="24" height="10" fill="#3a2d68" />
      <rect x="44" y="104" width="52" height="8" fill="#241947" />
      <rect x="24" y="112" width="92" height="10" fill="#4a3a6e" />
      <rect x="24" y="112" width="92" height="4" fill="#5d4a8a" />
      {[32, 48, 64, 80, 96].map((x) => (
        <rect key={x} x={x} y="117" width="10" height="3" fill="#9b7bff" />
      ))}
      {/* potted plant buddy */}
      <rect x="76" y="108" width="4" height="12" fill="#2a7a4c" />
      <rect x="64" y="98" width="18" height="10" fill="#3fae6a" />
      <rect x="86" y="100" width="16" height="9" fill="#2a7a4c" />
      <rect x="68" y="118" width="24" height="12" fill="#b3552e" />
      <rect x="68" y="118" width="24" height="4" fill="#8a3f20" />
      {/* sparkles */}
      <g fill="#ffd43b">
        <rect x="132" y="30" width="3" height="9" />
        <rect x="129" y="33" width="9" height="3" />
        <rect x="146" y="58" width="3" height="8" />
        <rect x="143" y="61" width="9" height="3" />
      </g>
    </svg>
  );
}
