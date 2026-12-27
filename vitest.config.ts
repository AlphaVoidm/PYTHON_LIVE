import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

export default defineConfig({
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./", import.meta.url)),
    },
  },
  test: {
    // Scope strictly to this project's tests — the workspace also holds
    // vendored agent skills under .agents/ with their own test files.
    include: ["tests/**/*.test.{ts,tsx}"],
    exclude: ["**/node_modules/**", ".agents/**"],
    environment: "node",
  },
});
