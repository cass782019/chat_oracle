import { useCallback, useRef, useState } from "react";
import { debateStreamUrl } from "../api";
import type { DebateConfig, Evento, Status, Veredito } from "../types";

interface UseDebateSSE {
  status: Status;
  eventos: Evento[];
  veredito: Veredito | null;
  debateId: number | null;
  erro: string | null;
  iniciar: (cfg: DebateConfig) => void;
}

/** Abre um EventSource para o SSE de debate e acumula os eventos por rodada. */
export function useDebateSSE(): UseDebateSSE {
  const [status, setStatus] = useState<Status>("vazio");
  const [eventos, setEventos] = useState<Evento[]>([]);
  const [veredito, setVeredito] = useState<Veredito | null>(null);
  const [debateId, setDebateId] = useState<number | null>(null);
  const [erro, setErro] = useState<string | null>(null);
  const esRef = useRef<EventSource | null>(null);

  const iniciar = useCallback((cfg: DebateConfig) => {
    esRef.current?.close();
    setStatus("carregando");
    setEventos([]);
    setVeredito(null);
    setDebateId(null);
    setErro(null);

    const es = new EventSource(debateStreamUrl(cfg));
    esRef.current = es;

    es.addEventListener("debate_iniciado", (e) => {
      const d = JSON.parse((e as MessageEvent).data);
      setDebateId(d.debate_id);
    });
    es.addEventListener("evento", (e) => {
      const ev = JSON.parse((e as MessageEvent).data) as Evento;
      setEventos((prev) => [...prev, ev]);
    });
    es.addEventListener("veredito", (e) => {
      const v = JSON.parse((e as MessageEvent).data) as Veredito;
      setVeredito(v);
    });
    es.addEventListener("erro", (e) => {
      const d = JSON.parse((e as MessageEvent).data);
      setErro(d.detalhe ?? "erro desconhecido");
      setStatus("erro");
      es.close();
    });
    es.addEventListener("fim", () => {
      setStatus((s) => (s === "erro" ? s : "concluido"));
      es.close();
    });
    es.onerror = () => {
      setErro("Falha de conexão com a API.");
      setStatus("erro");
      es.close();
    };
  }, []);

  return { status, eventos, veredito, debateId, erro, iniciar };
}
