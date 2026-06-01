# Onboarding: frontend-react

> Feature `005-frontend-react` — passo a passo para testar pela primeira vez.
> Data: 2026-06-01.

## Pré-requisitos

- Python 3.10+ com FastAPI/uvicorn (`pip install fastapi uvicorn`).
- Node.js 18+ e npm (para o Vite).
- Backend features 001-004 disponíveis em `backend/`.

## Backend (API)

1. **Testes da API (vozes fake):**
   ```
   cd backend
   python -m unittest tests.test_api -v
   ```
   Esperado: `POST /debate` emite eventos SSE e persiste; `GET /debate/{id}`
   recupera; `GET /conversas` lista.

2. **Subir a API:**
   ```
   cd backend
   uvicorn api.app:app --port 8100
   ```
   Swagger em `http://localhost:8100/docs`.

3. **Smoke do SSE (curl):**
   ```
   curl -N http://localhost:8100/debate/stream \
     --get --data-urlencode 'pergunta=A ou B?' \
     --data-urlencode 'vozes=claude,deepseek,gemini,codex' \
     --data-urlencode 'rodadas_max=2'
   ```
   Esperado: frames `event: evento` chegando, terminando com `event: veredito`
   e `event: fim`. (Com vozes reais offline, elas viram ausência; o veredito
   ainda chega.)

## Frontend

4. **Instalar e subir o dev server:**
   ```
   cd frontend
   npm install
   npm run dev
   ```
   Abrir `http://localhost:5173`.

5. **Fluxo no Modo Engenharia:**
   - Digite uma pergunta, escolha vozes e rodadas, clique Iniciar.
   - Acompanhe as rodadas aparecendo ao vivo.
   - Leia o veredito e confira o rodapé de participação (presente/ausente + motivo).

6. **Build de produção:**
   ```
   cd frontend
   npm run build
   ```
   Esperado: build sem erros de tipo.

## Resultado esperado

- Debate ao vivo via SSE, rodada a rodada.
- Veredito destacado + rodapé de participação por voz.
- Debate persistido (recuperável por `GET /debate/{id}` e no histórico).
- Backend indisponível → estado de erro claro na UI, sem quebrar.

## Como reverter

API e front são novos (`backend/api/`, `frontend/`). Parar os servidores e, se
quiser, apagar essas pastas. Nada das features 001-004 é alterado.
