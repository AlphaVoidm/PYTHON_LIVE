"use client";

import dynamic from "next/dynamic";
import { Loader2 } from "lucide-react";

/** Monaco is heavy — load the whole lab client-side, on lesson pages only. */
const CodeLab = dynamic(() => import("./CodeLab"), {
  ssr: false,
  loading: () => (
    <div className="pixel-panel my-6 p-6 flex items-center gap-3 text-muted">
      <Loader2 size={19} className="animate-spin" aria-hidden />
      <span className="font-display">Setting up the bench…</span>
    </div>
  ),
});

export default CodeLab;
