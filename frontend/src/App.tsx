import { useState } from "react";
import { DebateAoVivo } from "./components/DebateAoVivo";
import { Historico } from "./components/Historico";
import { Metricas } from "./components/Metricas";
import { ModoTabs } from "./components/ModoTabs";
import { PerguntaForm } from "./components/PerguntaForm";
import { Veredito } from "./components/Veredito";
import { useDebateSSE } from "./hooks/useDebateSSE";
import type { DebateConfig, Modo } from "./types";

const DICA_MODO: Record<Modo, string> = {
  engenharia: "Veredito técnico acionável, com rodapé de participação.",
  pesquisa: "Trilha detalhada por rodada e pontos de conflito expandidos.",
  experimento: "Métricas do debate e exportação em JSON.",
};

export default function App() {
  const { status, eventos, veredito, erro, iniciar } = useDebateSSE();
  const [refreshHist, setRefreshHist] = useState(0);
  const [modo, setModo] = useState<Modo>("engenharia");

  const onIniciar = (cfg: DebateConfig) => iniciar(cfg);

  return (
    <div className="app">
      <header className="topo">
        <h1>Chat Oracle</h1>
        <ModoTabs modo={modo} onModo={setModo} />
      </header>

      <p className="dica-modo">{DICA_MODO[modo]}</p>

      <main className="conteudo">
        <div className="coluna-principal">
          <PerguntaForm onIniciar={onIniciar} desabilitado={status === "carregando"} />

          {status === "carregando" && eventos.length === 0 && (
            <p className="estado">Iniciando o debate das vozes...</p>
          )}
          {status === "erro" && <p className="estado erro">⚠️ {erro}</p>}

          <DebateAoVivo eventos={eventos} detalhado={modo === "pesquisa"} />

          {modo === "experimento" && <Metricas eventos={eventos} veredito={veredito} />}

          {veredito && <Veredito veredito={veredito} conflitosAbertos={modo === "pesquisa"} />}

          {status === "concluido" && (
            <button className="link-recarregar" onClick={() => setRefreshHist((n) => n + 1)}>
              Atualizar histórico
            </button>
          )}
        </div>

        <Historico recarregar={refreshHist} />
      </main>
    </div>
  );
}
