import type { Evento } from "../types";

interface Props {
  eventos: Evento[];
  detalhado?: boolean;
}

const ROTULO: Record<string, string> = {
  proposta: "Proposta",
  critica: "Crítica",
  juiz: "Juiz",
  veredito: "Veredito",
  ausencia: "Ausência",
};

/** Renderiza os eventos agrupados por rodada, na ordem de chegada (ao vivo). */
export function DebateAoVivo({ eventos, detalhado = false }: Props) {
  if (eventos.length === 0) return null;

  const rodadas = Array.from(new Set(eventos.map((e) => e.rodada))).sort((a, b) => a - b);

  return (
    <section className="debate">
      {rodadas.map((rodada) => (
        <div className="rodada" key={rodada}>
          <h3>Rodada {rodada}</h3>
          {eventos
            .filter((e) => e.rodada === rodada)
            .map((e, i) => (
              <div className={`evento evento-${e.tipo}`} key={i}>
                <span className="evento-cabecalho">
                  {ROTULO[e.tipo] ?? e.tipo}
                  {e.voz ? ` · ${e.voz}` : ""}
                  {e.tipo === "ausencia" && e.status_voz ? ` (${e.status_voz})` : ""}
                  {detalhado && e.tipo !== "ausencia" && e.status_voz ? (
                    <em className="detalhe-status"> [{e.status_voz}]</em>
                  ) : null}
                </span>
                {e.tipo !== "ausencia" && <p>{e.conteudo}</p>}
              </div>
            ))}
        </div>
      ))}
    </section>
  );
}
