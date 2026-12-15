import { fileURLToPath, URL } from "node:url";
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import svgr from "vite-plugin-svgr";

// در توسعه، درخواست‌های API از طریق پروکسی وایت به بک‌اند لوکال می‌روند
// تا نیازی به ست‌کردن VITE_API_BASE_URL و درگیرشدن با CORS نباشد.
// در production مقدار VITE_API_BASE_URL از محیط خوانده می‌شود.
const API_PROXY = Object.fromEntries(
  [
    "/admin",
    "/accounts",
    "/movies",
    "/series",
    "/genres",
    "/comments",
    "/people",
    "/collections",
    "/search",
    "/ai",
    "/api",
    "/media",
    "/agent",
    "/support",
  ].map((path) => [path, { target: "http://localhost:8000", changeOrigin: true }])
);

export default defineConfig({
  plugins: [react(), svgr()],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/test/setup.js",
    css: false,
  },
  build: {
    // مرورگرهای مدرن؛ خروجی کوچک‌تر و سریع‌تر از target پیش‌فرضِ سازگار با قدیمی‌ها
    target: "es2022",
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes("node_modules")) return undefined;
          if (
            id.includes("/react/") ||
            id.includes("/react-dom/") ||
            id.includes("/react-router")
          ) {
            return "react-vendor";
          }
          if (id.includes("react-markdown") || id.includes("remark-gfm")) {
            return "markdown-vendor";
          }
          if (id.includes("lucide-react") || id.includes("react-icons")) {
            return "icons-vendor";
          }
          return undefined;
        },
      },
    },
  },
  server: {
    host: "0.0.0.0",
    port: 5173,
    allowedHosts: [".e2b.app"],
    proxy: API_PROXY,
  },
});
