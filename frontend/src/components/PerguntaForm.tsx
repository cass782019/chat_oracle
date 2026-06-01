import { useState } from "react";
import type { DebateConfig } from "../types";

const VOZES_PADRAO = ["claude", "deepseek", "gemini", "codex"];

interface Props {
  onIniciar: (cfg: DebateConfig) => void;
  desabilitado: boolean;
}

export function PerguntaForm({ onIniciar, desabilitado }: Props) {
  const [pergunta, setPergunta] = useState("");
  const [vozes, setVozes] = useState<string[]>(VOZES_PADRAO);
  const [rodadasMax, setRodadasMax] = useState(2);

  const toggleVoz = (v: string) =>
    setVozes((prev) => (prev.includes(v) ? prev.filter((x) => x !== v) : [...prev, v]));

  const submit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!pergunta.trim() || vozes.length === 0) return;
    onIniciar({
      pergunta: pergunta.trim(),
      vozes,
      juiz: vozes.includes("deepseek") ? "deepseek" : vozes[0],
      sintetizador: vozes.includes("claude") ? "claude" : vozes[0],
      rodadasMax,
    });
  };

  return (
    <form className="pergunta-form" onSubmit={submit}>
      <textarea
        placeholder="Faça uma pergunta técnica para o debate adversarial..."
        value={pergunta}
        onChange={(e) => setPergunta(e.target.value)}
        rows={3}
      />
      <div className="vozes">
        {VOZES_PADRAO.map((v) => (
          <label key={v}>
            <input type="checkbox" checked={vozes.includes(v)} onChange={() => toggleVoz(v)} />
            {v}
          </label>
        ))}
        <label className="rodadas">
          Rodadas:
          <input
            type="number"
            min={1}
            max={10}
            value={rodadasMax}
            onChange={(e) => setRodadasMax(Number(e.target.value))}
          />
        </label>
      </div>
      <button type="submit" disabled={desabilitado || !pergunta.trim() || vozes.length === 0}>
        {desabilitado ? "Debatendo..." : "Iniciar debate"}
      </button>
    </form>
  );
}
