import { useEffect, useState } from "react";
import { getConversas, getDebate } from "../api";
import type { ConversaResumo } from "../types";

interface Props {
  recarregar: number; // muda para forçar refresh após um debate
}

export function Historico({ recarregar }: Props) {
  const [conversas, setConversas] = useState<ConversaResumo[]>([]);
  const [erro, setErro] = useState<string | null>(null);
  const [aberto, setAberto] = useState<unknown | null>(null);

  useEffect(() => {
    getConversas()
      .then(setConversas)
      .catch((e) => setErro(String(e)));
  }, [recarregar]);

  return (
    <aside className="historico">
      <h3>Histórico</h3>
      {erro && <p className="aviso">Histórico indisponível.</p>}
      {conversas.length === 0 && !erro && <p className="vazio">Nenhuma conversa ainda.</p>}
      <ul>
        {conversas.map((c) => (
          <li key={c.id}>
            <button onClick={() => getDebate(c.id).then(setAberto).catch(() => setAberto(null))}>
              {c.titulo}
            </button>
          </li>
        ))}
      </ul>
      {aberto != null && (
        <details open className="debate-salvo">
          <summary>Debate selecionado</summary>
          <pre>{JSON.stringify(aberto, null, 2)}</pre>
        </details>
      )}
    </aside>
  );
}
