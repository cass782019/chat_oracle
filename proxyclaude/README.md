# Claude Pro/Max Proxy

API local compatível com OpenAI que usa sua assinatura **Claude.ai Pro/Max** — sem custos extras de API.

## Como funciona

```
Seu código  →  localhost:8000  →  Claude Agent SDK  →  Claude Code CLI  →  Claude.ai (sua assinatura)
               (FastAPI)          (Python)              (OAuth)             (Pro/Max)
```

## Setup rápido (Windows)

```
1. setup.bat        ← instala tudo + abre o browser para login
2. start.bat        ← inicia o servidor
3. test_proxy.py    ← testa se tudo funciona
```

## Setup rápido (Linux/macOS)

```bash
chmod +x setup.sh start.sh
./setup.sh          # instala tudo + abre o browser para login
./start.sh          # inicia o servidor
python test_proxy.py
```

## Pré-requisitos

- Python 3.10+
- Node.js / npm (para instalar Claude Code CLI)
- Assinatura Claude.ai Pro ou Max

## Modelos disponíveis

| Modelo              | ID                           | Descrição                    |
|---------------------|------------------------------|------------------------------|
| Claude Opus 4.6     | `claude-opus-4-6`            | Mais poderoso                |
| Claude Sonnet 4.6   | `claude-sonnet-4-6`          | Equilíbrio velocidade/poder  |
| Claude Haiku 4.5    | `claude-haiku-4-5-20251001`  | Mais rápido                  |

## Uso

### curl

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "claude-opus-4-6",
    "messages": [{"role": "user", "content": "Hello!"}]
  }'
```

### Python (requests)

```python
import requests

r = requests.post("http://localhost:8000/v1/chat/completions", json={
    "model": "claude-opus-4-6",
    "messages": [{"role": "user", "content": "Hello!"}]
})
print(r.json()["choices"][0]["message"]["content"])
```

### OpenAI SDK

```python
from openai import OpenAI

client = OpenAI(base_url="http://localhost:8000/v1", api_key="not-needed")
r = client.chat.completions.create(
    model="claude-opus-4-6",
    messages=[{"role": "user", "content": "Hello!"}]
)
print(r.choices[0].message.content)
```

### LangChain

```python
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model="claude-opus-4-6", base_url="http://localhost:8000/v1", api_key="not-needed")
print(llm.invoke("Hello!").content)
```

## Endpoints

| Método | Endpoint                    | Descrição                    |
|--------|-----------------------------|------------------------------|
| GET    | `/`                         | Info do servidor             |
| GET    | `/health`                   | Health check                 |
| GET    | `/v1/models`                | Lista modelos disponíveis    |
| POST   | `/v1/chat/completions`      | Chat completions (OpenAI)    |
| GET    | `/docs`                     | Documentação Swagger         |

## Porta customizada

```bash
set PORT=9000
start.bat
```

## Estrutura

```
proxyclaude/
├── setup.bat           # Setup Windows (instala deps + auth)
├── setup.sh            # Setup Linux/macOS
├── start.bat           # Inicia servidor Windows
├── start.sh            # Inicia servidor Linux/macOS
├── server.py           # Servidor FastAPI (proxy)
├── test_proxy.py       # Testes automatizados
├── example_client.py   # Exemplos de uso
├── requirements.txt    # Dependências Python
└── README.md           # Este arquivo
```
