import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const target = env.API_PROXY_TARGET || "http://localhost:8000";

  const proxied = [
    "/auth",
    "/user",
    "/planning-items",
    "/notifications",
    "/leaves",
    "/leave_balances",
    "/status",
  ];

  return {
    plugins: [react(), tailwindcss()],
    server: {
      host: "0.0.0.0",
      port: 5173,
      proxy: Object.fromEntries(
        proxied.map((path) => [path, { target, changeOrigin: true }]),
      ),
    },
  };
});
