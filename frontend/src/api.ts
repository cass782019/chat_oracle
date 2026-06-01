import type { ConversaResumo, DebateConfig } from "./types";

export const API_BASE =
  (import.meta.env.VITE_API_BASE as string | undefined) ?? "http://localhost:8100";

/** Monta a URL do SSE de debate (EventSource é GET-only). */
export function debateStreamUrl(cfg: DebateConfig): string {
  const p = new URLSearchParams();
  p.set("pergunta", cfg.pergunta);
  p.set("vozes", cfg.vozes.join(","));
  p.set("rodadas_max", String(cfg.rodadasMax));
  if (cfg.juiz) p.set("juiz", cfg.juiz);
  if (cfg.sintetizador) p.set("sintetizador", cfg.sintetizador);
  return `${API_BASE}/debate/stream?${p.toString()}`;
}

export async function getConversas(): Promise<ConversaResumo[]> {
  const r = await fetch(`${API_BASE}/conversas`);
  if (!r.ok) throw new Error(`GET /conversas falhou: ${r.status}`);
  return r.json();
}

export async function getDebate(id: number): Promise<unknown> {
  const r = await fetch(`${API_BASE}/debate/${id}`);
  if (!r.ok) throw new Error(`GET /debate/${id} falhou: ${r.status}`);
  return r.json();
}
