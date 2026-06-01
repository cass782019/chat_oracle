import type { Participacao } from "../types";

interface Props {
  participacao: Participacao[];
}

/** Rodapé que mostra quais vozes participaram e o motivo das ausentes (RN-03). */
export function RodapeParticipacao({ participacao }: Props) {
  if (participacao.length === 0) return null;
  return (
    <footer className="participacao">
      <strong>Participaram:</strong>
      {participacao.map((p) => (
        <span key={p.voz} className={p.presente ? "voz-presente" : "voz-ausente"}>
          {p.voz} {p.presente ? "✅" : `⚠️ (${p.motivo ?? "ausente"})`}
        </span>
      ))}
    </footer>
  );
}
