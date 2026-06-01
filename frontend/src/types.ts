export type TipoEvento =
  | "proposta"
  | "critica"
  | "juiz"
  | "veredito"
  | "ausencia";

export interface Evento {
  rodada: number;
  tipo: TipoEvento;
  voz: string | null;
  conteudo: string;
  status_voz: string | null;
}

export interface Participacao {
  voz: string;
  presente: boolean;
  motivo: string | null;
}

export interface Veredito {
  texto: string;
  consenso: boolean;
  conflitos: unknown[];
  participacao: Participacao[];
}

export interface DebateConfig {
  pergunta: string;
  vozes: string[];
  juiz?: string;
  sintetizador?: string;
  rodadasMax: number;
}

export type Status = "vazio" | "carregando" | "erro" | "concluido";

export type Modo = "engenharia" | "pesquisa" | "experimento";

export interface ConversaResumo {
  id: number;
  titulo: string;
  tags: string | null;
  criado_em: string;
}
