import type { Evento, Veredito } from "../types";

function baixarJSON(nome: string, dados: unknown) {
  const blob = new Blob([JSON.stringify(dados, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = nome;
  a.click();
  URL.revokeObjectURL(url);
}

interface Props {
  eventos: Evento[];
  veredito: Veredito | null;
}

/** Painel do Modo Experimento/Benchmark: métricas + exportação. */
export function Metricas({ eventos, veredito }: Props) {
  const conta = (t: string) => eventos.filter((e) => e.tipo === t).length;
  const presentes = veredito ? veredito.participacao.filter((p) => p.presente).length : 0;
  const total = veredito ? veredito.participacao.length : 0;

  const grade: { valor: string; rotulo: string }[] = [
    { valor: String(conta("proposta")), rotulo: "propostas" },
    { valor: String(conta("critica")), rotulo: "críticas" },
    { valor: String(conta("juiz")), rotulo: "rodadas de juiz" },
    { valor: String(conta("ausencia")), rotulo: "ausências" },
    { valor: `${presentes}/${total}`, rotulo: "vozes presentes" },
    { valor: veredito ? (veredito.consenso ? "sim" : "não") : "—", rotulo: "consenso" },
  ];

  return (
    <section className="metricas">
      <header>
        <h2>Métricas do debate</h2>
        <button
          disabled={!veredito}
          onClick={() => baixarJSON("debate.json", { eventos, veredito })}
        >
          Exportar JSON
        </button>
      </header>
      <ul className="grade-metricas">
        {grade.map((m) => (
          <li key={m.rotulo}>
            <span className="valor">{m.valor}</span>
            <span className="rotulo">{m.rotulo}</span>
          </li>
        ))}
      </ul>
    </section>
  );
}
