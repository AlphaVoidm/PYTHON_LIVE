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
      {/* explorer beside the path (chunky v2, wizard system): cap, backpack, stick */}
      <g>
        {/* backpack + bedroll protruding left, clear of the torso */}
        <rect x="180" y="182" width="15" height="6" fill="#d64541" />
        <rect x="180" y="182" width="15" height="2" fill="#e86a5a" />
        <rect x="181" y="188" width="13" height="30" fill="#8a5a2b" />
        <rect x="181" y="188" width="13" height="6" fill="#a8743c" />
        <rect x="191" y="188" width="3" height="30" fill="#6b4423" />
        {/* walking stick: one continuous diagonal the hand grips */}
        <rect x="214" y="202" width="5" height="7" fill="#7a5230" />
        <rect x="217" y="209" width="5" height="7" fill="#7a5230" />
        <rect x="220" y="216" width="5" height="7" fill="#7a5230" />
        <rect x="223" y="223" width="5" height="9" fill="#654222" />
        <rect x="214" y="202" width="2" height="14" fill="#9a6b40" />
        {/* legs + boots */}
        <rect x="196" y="208" width="8" height="13" fill="#21506b" />
        <rect x="206" y="208" width="8" height="13" fill="#1a4059" />
        <rect x="195" y="221" width="10" height="8" fill="#2b2118" />
        <rect x="205" y="221" width="10" height="8" fill="#2b2118" />
        <rect x="195" y="221" width="10" height="3" fill="#4a3826" />
        <rect x="205" y="221" width="10" height="3" fill="#4a3826" />
        {/* jacket: light / shade bands, belt */}
        <rect x="193" y="190" width="22" height="19" fill="#2a7a8c" />
        <rect x="193" y="190" width="6" height="19" fill="#3fa3b8" />
        <rect x="210" y="190" width="5" height="19" fill="#1d5a68" />
        <rect x="193" y="205" width="22" height="4" fill="#8a5a2b" />
        <rect x="202" y="206" width="5" height="3" fill="#ffd43b" />
        {/* arms: left down, right hand grips stick */}
        <rect x="189" y="192" width="5" height="13" fill="#1d5a68" />
        <rect x="213" y="194" width="6" height="6" fill="#2a7a8c" />
        <rect x="215" y="200" width="5" height="6" fill="#f2c79b" />
        {/* head: skin shade band, 2x3 dark eyes (small-figure face law) */}
        <rect x="195" y="177" width="18" height="14" fill="#f2c79b" />
        <rect x="209" y="177" width="4" height="14" fill="#eabd8f" />
        <rect x="198" y="184" width="4" height="5" fill="#1b1136" />
        <rect x="206" y="184" width="4" height="5" fill="#1b1136" />
        {/* cap: crown, shade band, front brim, gold button */}
        <rect x="194" y="169" width="20" height="9" fill="#d64541" />
        <rect x="194" y="175" width="20" height="3" fill="#b23a36" />
        <rect x="196" y="169" width="7" height="3" fill="#e86a5a" />
        <rect x="209" y="177" width="11" height="4" fill="#b23a36" />
        <rect x="202" y="166" width="5" height="4" fill="#ffd43b" />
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
 * Pixel wizard (v3 — chunky bold sprite, reference-style).
 * Big readable shapes at small display sizes: starry bent-tip hat,
 * huge strand-shaded beard, belted robe, orb staff. 160x200 grid.
 */
export function PixelWizard({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 160 200" className={className} aria-hidden="true" shapeRendering="crispEdges">
      {/* staff + orb (behind hand) */}
      <rect x="128" y="34" width="7" height="158" fill="#8a5a2b" />
      <rect x="128" y="34" width="3" height="158" fill="#6b4423" />
      <rect x="120" y="14" width="23" height="23" fill="#ffb020" />
      <rect x="124" y="10" width="15" height="31" fill="#ffb020" />
      <rect x="116" y="20" width="31" height="11" fill="#ffb020" />
      <rect x="126" y="20" width="11" height="11" fill="#ffe3a3" />
      <rect x="129" y="23" width="4" height="4" fill="#fff7e0" />
      {/* robe: shoulders to wide hem, side shadow, front panel */}
      <rect x="36" y="104" width="92" height="84" fill="#2f4b9e" />
      <rect x="36" y="104" width="92" height="12" fill="#3d63c4" />
      <rect x="36" y="104" width="10" height="84" fill="#1d2c5e" />
      <rect x="118" y="104" width="10" height="84" fill="#1d2c5e" />
      <rect x="66" y="116" width="32" height="72" fill="#3d63c4" />
      <rect x="52" y="134" width="6" height="42" fill="#1d2c5e" />
      <rect x="106" y="134" width="6" height="42" fill="#1d2c5e" />
      {/* belt + buckle */}
      <rect x="36" y="132" width="92" height="11" fill="#8a5a2b" />
      <rect x="74" y="133" width="16" height="9" fill="#ffd43b" />
      <rect x="77" y="136" width="10" height="4" fill="#8a5a2b" />
      {/* hem + boots */}
      <rect x="32" y="184" width="100" height="8" fill="#16224a" />
      <rect x="46" y="192" width="22" height="8" fill="#5b3a24" />
      <rect x="96" y="192" width="22" height="8" fill="#5b3a24" />
      {/* sleeves + hands (right hand grips staff) */}
      <rect x="20" y="108" width="18" height="40" fill="#2f4b9e" />
      <rect x="20" y="108" width="18" height="9" fill="#3d63c4" />
      <rect x="22" y="146" width="14" height="12" fill="#f2c79b" />
      <rect x="124" y="104" width="18" height="36" fill="#2f4b9e" />
      <rect x="124" y="104" width="18" height="9" fill="#3d63c4" />
      <rect x="124" y="138" width="16" height="12" fill="#f2c79b" />
      {/* robe stars */}
      <g fill="#ffd43b">
        <rect x="50" y="152" width="4" height="12" />
        <rect x="46" y="156" width="12" height="4" />
        <rect x="104" y="162" width="4" height="12" />
        <rect x="100" y="166" width="12" height="4" />
      </g>
      {/* beard: big volume tapering to a point, strand shading */}
      <rect x="52" y="88" width="60" height="18" fill="#eef2fa" />
      <rect x="54" y="106" width="56" height="20" fill="#eef2fa" />
      <rect x="58" y="126" width="48" height="18" fill="#dde5f2" />
      <rect x="64" y="144" width="36" height="16" fill="#dde5f2" />
      <rect x="70" y="160" width="24" height="14" fill="#eef2fa" />
      <rect x="76" y="174" width="12" height="10" fill="#eef2fa" />
      <g fill="#aebbd2">
        <rect x="62" y="108" width="4" height="34" />
        <rect x="76" y="128" width="4" height="34" />
        <rect x="92" y="108" width="4" height="40" />
        <rect x="68" y="148" width="4" height="20" />
        <rect x="84" y="150" width="4" height="18" />
      </g>
      {/* face */}
      <rect x="54" y="60" width="56" height="32" fill="#f2c79b" />
      <rect x="54" y="60" width="56" height="7" fill="#eabd8f" />
      <rect x="58" y="70" width="14" height="5" fill="#eef2fa" />
      <rect x="92" y="70" width="14" height="5" fill="#eef2fa" />
      <rect x="61" y="77" width="8" height="8" fill="#1b1136" />
      <rect x="95" y="77" width="8" height="8" fill="#1b1136" />
      <rect x="63" y="78" width="3" height="3" fill="#ffffff" />
      <rect x="97" y="78" width="3" height="3" fill="#ffffff" />
      <rect x="79" y="79" width="6" height="9" fill="#eabd8f" />
      <rect x="56" y="82" width="8" height="5" fill="#f0a38a" opacity="0.75" />
      <rect x="100" y="82" width="8" height="5" fill="#f0a38a" opacity="0.75" />
      {/* hat: wide brim, stepped crown bending to a tip, gold band + stars */}
      <rect x="38" y="52" width="88" height="10" fill="#4a2f8f" />
      <rect x="38" y="52" width="88" height="3" fill="#6d4fc2" />
      <rect x="48" y="26" width="64" height="28" fill="#6d4fc2" />
      <rect x="48" y="26" width="64" height="7" fill="#59389e" />
      <rect x="60" y="12" width="44" height="16" fill="#6d4fc2" />
      <rect x="84" y="2" width="28" height="12" fill="#59389e" />
      <rect x="96" y="0" width="16" height="6" fill="#6d4fc2" />
      <rect x="48" y="44" width="64" height="8" fill="#ffd43b" />
      <g fill="#ffd43b">
        <rect x="64" y="30" width="4" height="12" />
        <rect x="60" y="34" width="12" height="4" />
        <rect x="88" y="16" width="4" height="11" />
        <rect x="84" y="20" width="12" height="4" />
        <rect x="102" y="6" width="3" height="3" fill="#ffe3a3" />
      </g>
    </svg>
  );
}

/** Hero portrait for the level chip: spiky hair, shaded hoodie (32x32, wizard system). */
export function PixelAvatar({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true" shapeRendering="crispEdges">
      <rect x="0" y="0" width="32" height="32" fill="#2b2150" />
      {/* spiky hair: dark outline row, base red, orange top-lights */}
      <rect x="5" y="5" width="22" height="2" fill="#150d28" />
      <g fill="#d64541">
        <rect x="6" y="6" width="20" height="6" />
        <rect x="4" y="3" width="6" height="5" />
        <rect x="11" y="1" width="7" height="6" />
        <rect x="20" y="2" width="6" height="5" />
      </g>
      <rect x="5" y="3" width="6" height="2" fill="#150d28" />
      <rect x="12" y="1" width="7" height="2" fill="#150d28" />
      <rect x="21" y="2" width="6" height="2" fill="#150d28" />
      <rect x="8" y="4" width="5" height="3" fill="#e86a3a" />
      <rect x="18" y="3" width="5" height="3" fill="#e86a3a" />
      <rect x="6" y="10" width="20" height="2" fill="#b23a36" />
      {/* face: outline columns, shade band, jewel eyes with catchlights, blush — no mouth */}
      <rect x="6" y="11" width="1" height="14" fill="#150d28" />
      <rect x="25" y="11" width="1" height="14" fill="#150d28" />
      <rect x="7" y="11" width="18" height="14" fill="#f2c79b" />
      <rect x="21" y="11" width="4" height="14" fill="#eabd8f" />
      <rect x="10" y="15" width="4" height="6" fill="#1b1136" />
      <rect x="19" y="15" width="4" height="6" fill="#1b1136" />
      <rect x="11" y="16" width="2" height="2" fill="#ffffff" />
      <rect x="20" y="16" width="2" height="2" fill="#ffffff" />
      <rect x="8" y="20" width="3" height="2" fill="#f0a38a" opacity="0.8" />
      <rect x="22" y="20" width="3" height="2" fill="#f0a38a" opacity="0.8" />
      {/* neck + shaded hoodie with zipper */}
      <rect x="13" y="25" width="6" height="3" fill="#eabd8f" />
      <rect x="6" y="27" width="20" height="5" fill="#2f6fed" />
      <rect x="21" y="27" width="5" height="5" fill="#2456c4" />
      <rect x="6" y="27" width="20" height="1" fill="#5b8ff5" />
      <rect x="15" y="27" width="2" height="5" fill="#dbe7ff" />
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

/** Detailed sidebar landscape (rail footer): castle, river, explorer, portal. 300x200. */
export function PixelSidebarScene({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 300 200" className={className} aria-hidden="true" shapeRendering="crispEdges" preserveAspectRatio="xMidYMid slice">
      {/* dusk sky */}
      <rect x="0" y="0" width="300" height="200" fill="#2a1a52" />
      <rect x="0" y="46" width="300" height="34" fill="#3d2468" />
      <rect x="0" y="74" width="300" height="30" fill="#57386e" />
      <rect x="196" y="10" width="26" height="26" fill="#f4e9c8" />
      <rect x="192" y="16" width="34" height="14" fill="#f4e9c8" />
      {[[20,16],[70,26],[130,12],[170,30],[250,44],[40,52],[110,40]].map(([x,y],i)=>(
        <rect key={i} x={x} y={y} width="3" height="3" fill="#cfe0ff" opacity="0.8" />
      ))}
      {/* far hills + ground */}
      <path d="M0 108 L80 92 L170 104 L300 96 L300 200 L0 200 Z" fill="#1e4d36" />
      <path d="M0 128 L120 114 L300 126 L300 200 L0 200 Z" fill="#265c40" />
      <path d="M0 162 L300 156 L300 200 L0 200 Z" fill="#1a4030" />
      {/* castle (left): stone walls, purple roofs, gold windows, flag */}
      <g>
        <rect x="16" y="66" width="20" height="62" fill="#8d94a8" />
        <rect x="16" y="66" width="20" height="8" fill="#aab1c4" />
        <path d="M12 68 L26 48 L40 68 Z" fill="#6d4fc2" />
        <rect x="40" y="78" width="30" height="50" fill="#7d8499" />
        <path d="M36 80 L55 58 L74 80 Z" fill="#59389e" />
        <rect x="74" y="60" width="18" height="68" fill="#8d94a8" />
        <rect x="74" y="60" width="18" height="8" fill="#aab1c4" />
        <path d="M70 62 L83 42 L96 62 Z" fill="#6d4fc2" />
        <rect x="47" y="104" width="12" height="24" fill="#241947" />
        <rect x="22" y="80" width="6" height="10" fill="#ffd43b" />
        <rect x="52" y="90" width="6" height="9" fill="#ffd43b" />
        <rect x="80" y="76" width="6" height="10" fill="#ffd43b" />
        <rect x="82" y="30" width="3" height="14" fill="#241947" />
        <rect x="85" y="30" width="13" height="7" fill="#ff7a7a" />
      </g>
      {/* round trees */}
      <g>
        <rect x="118" y="96" width="7" height="22" fill="#4a3826" />
        <rect x="102" y="76" width="38" height="22" fill="#1d5c3a" />
        <rect x="108" y="68" width="26" height="12" fill="#2a7a4c" />
        <rect x="210" y="100" width="7" height="20" fill="#4a3826" />
        <rect x="196" y="82" width="34" height="20" fill="#174a2e" />
        <rect x="202" y="74" width="22" height="11" fill="#1d5c3a" />
      </g>
      {/* winding river */}
      <path d="M148 112 L162 128 L150 150 L168 176 L186 200 L132 200 L140 172 L128 146 L138 126 Z" fill="#2f6fb8" />
      <path d="M152 116 L160 130 L150 150 L164 176 L176 200 L156 200 L146 172 L138 148 L144 128 Z" fill="#4a90d9" />
      <g fill="#9fd4ff">
        <rect x="150" y="132" width="9" height="3" />
        <rect x="144" y="156" width="10" height="3" />
        <rect x="158" y="180" width="12" height="3" />
      </g>
      {/* glowing portal (right) */}
      <g>
        <rect x="246" y="84" width="38" height="66" fill="#8d94a8" />
        <rect x="246" y="84" width="38" height="8" fill="#aab1c4" />
        <path d="M246 92 L265 72 L284 92 Z" fill="#8d94a8" />
        <rect x="253" y="96" width="24" height="54" fill="#7c5cd6" />
        <rect x="258" y="102" width="14" height="48" fill="#a78bfa" />
        <rect x="262" y="110" width="6" height="40" fill="#e9d5ff" />
      </g>
      <rect x="240" y="104" width="4" height="4" fill="#ffd43b" />
      <rect x="288" y="120" width="4" height="4" fill="#ffd43b" />
      {/* explorer on the riverbank (chunky v2): bedroll, backpack, scarf, lantern */}
      <g>
        {/* lantern arm + lantern protruding right */}
        <rect x="128" y="152" width="10" height="6" fill="#2a7a8c" />
        <rect x="136" y="150" width="6" height="8" fill="#f2c79b" />
        <rect x="141" y="146" width="13" height="17" fill="#c9a227" />
        <rect x="143" y="149" width="9" height="11" fill="#ffd43b" />
        <rect x="146" y="151" width="4" height="7" fill="#fff3bf" />
        <rect x="145" y="142" width="5" height="4" fill="#8a6a16" />
        {/* backpack + bedroll protruding left */}
        <rect x="88" y="140" width="17" height="7" fill="#d64541" />
        <rect x="88" y="140" width="17" height="3" fill="#e86a5a" />
        <rect x="90" y="147" width="13" height="25" fill="#8a5a2b" />
        <rect x="90" y="147" width="13" height="5" fill="#a8743c" />
        <rect x="100" y="147" width="3" height="25" fill="#6b4423" />
        {/* legs + boots */}
        <rect x="104" y="176" width="9" height="13" fill="#2c3a7a" />
        <rect x="116" y="176" width="9" height="13" fill="#232f66" />
        <rect x="102" y="189" width="12" height="7" fill="#2b2118" />
        <rect x="115" y="189" width="12" height="7" fill="#2b2118" />
        <rect x="102" y="189" width="12" height="3" fill="#4a3826" />
        <rect x="115" y="189" width="12" height="3" fill="#4a3826" />
        {/* jacket bands + gold scarf with tail */}
        <rect x="100" y="150" width="28" height="27" fill="#2a7a8c" />
        <rect x="100" y="150" width="8" height="27" fill="#3fa3b8" />
        <rect x="120" y="150" width="8" height="27" fill="#1d5a68" />
        <rect x="100" y="146" width="28" height="7" fill="#ffb020" />
        <rect x="100" y="146" width="28" height="2" fill="#ffcf6b" />
        <rect x="124" y="152" width="6" height="11" fill="#e0951a" />
        {/* left arm down */}
        <rect x="96" y="154" width="6" height="15" fill="#1d5a68" />
        <rect x="97" y="169" width="5" height="5" fill="#f2c79b" />
        {/* head: shade band, jewel eyes + catchlights, blush */}
        <rect x="102" y="122" width="24" height="24" fill="#f2c79b" />
        <rect x="120" y="122" width="6" height="24" fill="#eabd8f" />
        <rect x="108" y="134" width="4" height="6" fill="#1b1136" />
        <rect x="118" y="134" width="4" height="6" fill="#1b1136" />
        <rect x="109" y="135" width="2" height="2" fill="#ffffff" />
        <rect x="119" y="135" width="2" height="2" fill="#ffffff" />
        <rect x="104" y="142" width="4" height="3" fill="#f0a38a" opacity="0.7" />
        <rect x="121" y="142" width="4" height="3" fill="#f0a38a" opacity="0.7" />
        {/* cap: crown, light band, front brim, gold button */}
        <rect x="100" y="112" width="28" height="12" fill="#d64541" />
        <rect x="100" y="112" width="28" height="4" fill="#e86a5a" />
        <rect x="100" y="121" width="28" height="3" fill="#b23a36" />
        <rect x="124" y="122" width="13" height="5" fill="#b23a36" />
        <rect x="112" y="109" width="5" height="4" fill="#ffd43b" />
      </g>
      {/* signpost + flowers + tufts */}
      <rect x="198" y="158" width="5" height="24" fill="#4a3826" />
      <rect x="188" y="158" width="24" height="8" fill="#8a5a2b" />
      <g>
        <rect x="30" y="176" width="4" height="4" fill="#ff7a7a" />
        <rect x="86" y="186" width="4" height="4" fill="#ffd43b" />
        <rect x="222" y="182" width="4" height="4" fill="#ff7a7a" />
        <rect x="262" y="192" width="4" height="4" fill="#e9d5ff" />
      </g>
      {[14, 60, 96, 176, 240, 272].map((x) => (
        <g key={x} fill="#2a7a4c">
          <rect x={x} y="188" width="4" height="10" />
          <rect x={x + 7} y="192" width="4" height="8" />
          <rect x={x + 14} y="187" width="4" height="11" />
        </g>
      ))}
    </svg>
  );
}

/** Green dino mascot for the header lockup (reference logo character, 72x56). */
export function PixelDino({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 72 56" className={className} aria-hidden="true" shapeRendering="crispEdges">
      {/* silhouette backing = crisp dark outline */}
      <rect x="14" y="13" width="54" height="30" fill="#0b2013" />
      <rect x="5" y="27" width="33" height="31" fill="#0b2013" />
      {/* gold back spikes */}
      <g fill="#ffd43b">
        <rect x="6" y="14" width="8" height="10" />
        <rect x="15" y="6" width="9" height="12" />
        <rect x="26" y="2" width="9" height="12" />
        <rect x="38" y="4" width="8" height="11" />
        <rect x="49" y="8" width="7" height="10" />
      </g>
      <rect x="26" y="2" width="9" height="3" fill="#ffe3a3" />
      {/* neck + shade + cream belly front */}
      <rect x="8" y="30" width="26" height="26" fill="#3fae6a" />
      <rect x="29" y="30" width="5" height="26" fill="#2a7a4c" />
      <rect x="29" y="40" width="7" height="16" fill="#f4e9c8" />
      <rect x="29" y="53" width="7" height="3" fill="#e2d3a2" />
      {/* head: light crown band, snout, cream jaw */}
      <rect x="16" y="15" width="50" height="26" fill="#3fae6a" />
      <rect x="16" y="15" width="50" height="6" fill="#58d68d" />
      <rect x="50" y="25" width="16" height="16" fill="#58d68d" />
      <rect x="42" y="37" width="24" height="7" fill="#f4e9c8" />
      <rect x="42" y="41" width="24" height="3" fill="#e2d3a2" />
      {/* cheek + brow */}
      <rect x="34" y="28" width="10" height="8" fill="#7ee2a8" />
      <rect x="41" y="18" width="14" height="4" fill="#1d5c3a" />
      {/* eye with catchlight, nostril, smile line */}
      <rect x="43" y="21" width="8" height="10" fill="#150d28" />
      <rect x="45" y="23" width="3" height="3" fill="#ffffff" />
      <rect x="60" y="30" width="4" height="4" fill="#150d28" />
      <rect x="52" y="37" width="13" height="3" fill="#1d5c3a" />
    </svg>
  );
}
