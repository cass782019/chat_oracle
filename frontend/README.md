# Chat Oracle — Frontend (Modo Engenharia)

Interface React + TypeScript (Vite) do Chat Oracle. Feature `005-frontend-react`.
Consome a API FastAPI (`backend/api/`) via SSE + REST.

## Subir tudo

**1. API (backend):**
```
cd backend
pip install fastapi uvicorn         # se ainda não tiver
uvicorn api.app:app --port 8100
```

**2. Frontend (este diretório):**
```
cd frontend
npm install
npm run dev          # http://localhost:5173
```

> A URL da API é `http://localhost:8100` por padrão; mude com `VITE_API_BASE`.

## Fluxo (Modo Engenharia)

1. Digite a pergunta, escolha as vozes (claude/deepseek/gemini/codex) e o nº de rodadas.
2. Clique **Iniciar debate** — o `EventSource` abre o SSE de `GET /debate/stream`.
3. As rodadas aparecem **ao vivo** (proposta → crítica → juiz), agrupadas por rodada.
4. O **veredito** é exibido destacado, com selo de consenso/divergência.
5. O **rodapé de participação** mostra cada voz ✅ presente ou ⚠️ ausente (+ motivo).
6. O **histórico** lista conversas salvas e reabre um debate.

## Estrutura

```
src/
├── App.tsx              Modo Engenharia (estados vazio/carregando/erro/concluído)
├── api.ts               client REST + URL do SSE
├── types.ts             tipos (Evento, Veredito, Participacao, ...)
├── hooks/useDebateSSE   EventSource → acumula eventos por rodada + veredito
└── components/          PerguntaForm, DebateAoVivo, Veredito, RodapeParticipacao, Historico
```

## Não-objetivos do MVP

- Modos Pesquisa Qualitativa e Experimento/Benchmark (roadmap).
- Autenticação / multiusuário.
