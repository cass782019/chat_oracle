import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// Dev server em 5173 (origem permitida pelo CORS da API).
export default defineConfig({
  plugins: [react()],
  server: { port: 5173 },
});
