import type { Modo } from "../types";

const MODOS: { id: Modo; rotulo: string; dica: string }[] = [
  { id: "engenharia", rotulo: "Engenharia", dica: "Veredito técnico acionável" },
  { id: "pesquisa", rotulo: "Pesquisa Qualitativa", dica: "Trilha detalhada e conflitos" },
  { id: "experimento", rotulo: "Experimento / Benchmark", dica: "Métricas e exportação" },
];

interface Props {
  modo: Modo;
  onModo: (m: Modo) => void;
}

export function ModoTabs({ modo, onModo }: Props) {
  return (
    <nav className="modo-tabs" role="tablist" aria-label="Modo de operação">
      {MODOS.map((m) => (
        <button
          key={m.id}
          role="tab"
          aria-selected={m.id === modo}
          className={m.id === modo ? "ativo" : ""}
          title={m.dica}
          onClick={() => onModo(m.id)}
        >
          {m.rotulo}
        </button>
      ))}
    </nav>
  );
}
