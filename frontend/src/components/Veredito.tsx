import type { Veredito as VeredictoT } from "../types";
import { RodapeParticipacao } from "./RodapeParticipacao";

interface Props {
  veredito: VeredictoT;
  conflitosAbertos?: boolean;
}

export function Veredito({ veredito, conflitosAbertos = false }: Props) {
  return (
    <section className="veredito">
      <header>
        <h2>Veredito</h2>
        <span className={`selo ${veredito.consenso ? "consenso" : "divergencia"}`}>
          {veredito.consenso ? "Consenso" : "Divergência persistente"}
        </span>
      </header>
      <p className="veredito-texto">{veredito.texto}</p>

      {veredito.conflitos.length > 0 && (
        <details className="conflitos" open={conflitosAbertos}>
          <summary>{veredito.conflitos.length} ponto(s) de conflito</summary>
          <pre>{JSON.stringify(veredito.conflitos, null, 2)}</pre>
        </details>
      )}

      <RodapeParticipacao participacao={veredito.participacao} />
    </section>
  );
}
