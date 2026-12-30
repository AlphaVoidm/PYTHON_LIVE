/**
 * The Night Lab bench (round 8 rebuild, designed from scratch).
 * A painted pixel-art study scene plate — bookshelf, glowing monitor,
 * lamp, moon window — with the generated green snake sprite sitting
 * on the empty left-center of the painted desktop. No rect furniture.
 */
export default function PixelWorkshop({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 640 360"
      className={className}
      role="img"
      aria-label="Painted pixel-art scene of a cosy night study: a bookshelf, a desk with a glowing monitor, lamp and plant, a round window with the moon, and a small green snake sitting on the desk."
      preserveAspectRatio="xMidYMid slice"
    >
      {/* painted workshop plate: room, desk, monitor, bookshelf, window — smooth scaling */}
      <image href="/assets/bundle/workshop-plate.webp" x={0} y={0} width={640} height={360} preserveAspectRatio="xMidYMid slice" />
      {/* snake mascot: generated pixel sprite on the bare desktop */}
      <image href="/assets/bundle/snake.webp" x={150} y={162} width={84} height={60} style={{ imageRendering: "pixelated" }} />
    </svg>
  );
}
