# Jarvis — Assistente de IA Local

Assistente pessoal rodando **100% localmente**, sem internet, sem custo de API.  
Acessível por qualquer dispositivo na sua rede Wi-Fi.  
Backend construído com **Clean Architecture** — escalável, testável e sem acoplamento.

---

## Pré-requisitos

### 1. Python 3.11+
Baixe em: https://www.python.org/downloads/  
> **Importante:** marque *"Add Python to PATH"* na instalação (Windows).

### 2. Ollama
Baixe em: https://ollama.ai/download  
Após instalar, abra o terminal e rode:

```
ollama pull llama3.2
```

Isso baixa o modelo (~2 GB). Só precisa fazer uma vez.

**Outros modelos recomendados:**
```
ollama pull mistral          # Muito bom para raciocínio, 4 GB
ollama pull qwen2.5:7b       # Excelente em português, 4 GB
ollama pull llama3.2:1b      # Leve, para PCs fracos, 600 MB
```

---

## Como rodar

### Opção fácil (Windows): clique duas vezes em `start.bat`

### Manual (qualquer OS)

**Terminal 1 — Ollama:**
```bash
ollama serve
```

**Terminal 2 — Backend + Frontend:**
```bash
cd jarvis

# Cria e ativa o ambiente virtual
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux / macOS

# Instala dependências
pip install -r backend/requirements.txt

# Inicia o servidor (serve backend E frontend juntos)
python -m backend
```

Acesse: **http://localhost:8000**

O Uvicorn serve o frontend estático automaticamente — não é necessário servidor separado.

---

## Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto para sobrescrever os padrões:

```env
# URL do Ollama (padrão: local)
OLLAMA_URL=http://localhost:11434

# Modelo padrão
OLLAMA_DEFAULT_MODEL=llama3.2

# Timeouts (segundos)
OLLAMA_HEALTH_TIMEOUT=5
OLLAMA_MODELS_TIMEOUT=10
OLLAMA_CHAT_TIMEOUT=120

# Personalidade do assistente
SYSTEM_PROMPT="Você é Jarvis, um assistente pessoal..."
```

---

## Acessar de outro dispositivo na rede

1. Descubra o IP do seu PC:
   - **Windows:** `ipconfig` → "Endereço IPv4" (ex: `192.168.1.42`)
   - **Linux/macOS:** `ip addr` ou `ifconfig`

2. No celular ou outro PC, abra o navegador:
   ```
   http://192.168.1.42:8000
   ```

---

## Documentação da API

Com o servidor rodando, acesse:

- **Swagger UI:** http://localhost:8000/api/docs
- **ReDoc:**       http://localhost:8000/api/redoc

---

## Estrutura do projeto

```
jarvis/
├── backend/
│   ├── domain/                  # Regras de negócio puras (sem dependências)
│   │   ├── entities/            # Message, Conversation, AIModel
│   │   ├── ports/               # Interfaces (ILanguageModelGateway, IConversationRepository)
│   │   └── exceptions/          # Erros de domínio
│   │
│   ├── application/             # Casos de uso (orquestração)
│   │   ├── use_cases/           # CheckHealth, ListModels, StreamChat, CompleteChat
│   │   └── dtos/                # Objetos de transferência entre camadas
│   │
│   ├── infrastructure/          # Implementações concretas (detalhes técnicos)
│   │   ├── ollama/              # Cliente HTTP + Gateway do Ollama
│   │   └── persistence/         # Repositório em memória (futuro: SQLite)
│   │
│   ├── interface/               # Adaptadores de entrada (HTTP)
│   │   ├── http/
│   │   │   ├── routers/         # health_router, models_router, chat_router
│   │   │   ├── schemas/         # Schemas Pydantic de entrada/saída
│   │   │   └── dependencies.py  # Container de injeção de dependência
│   │   └── middleware/          # Logging de requests
│   │
│   ├── app.py                   # App factory (composição final)
│   ├── __main__.py              # Entry point
│   └── requirements.txt
│
├── frontend/
│   ├── index.html               # Markup semântico
│   ├── style.css                # Design system + componentes
│   └── app.js                   # Módulos: Config, API, ChatState, UI, App
│
├── .env                         # Variáveis de ambiente (não versionar!)
├── start.bat                    # Script de inicialização (Windows)
└── README.md
```

---

## Personalizar o assistente

Edite `SYSTEM_PROMPT` no `.env` ou em `backend/infrastructure/ollama/settings.py`:

```env
SYSTEM_PROMPT="Você é Jarvis. Responda de forma técnica e objetiva.
Você é especialista em automação doméstica e Home Assistant."
```

---

## Trocar o provedor de LLM

Graças à Clean Architecture, trocar de Ollama para OpenAI, Anthropic ou qualquer outro provedor **não requer mudanças nos casos de uso nem no frontend**.

Basta:
1. Criar um novo gateway em `backend/infrastructure/<provedor>/gateway.py` que implemente `ILanguageModelGateway`
2. Atualizar `backend/interface/http/dependencies.py` para usar o novo gateway

Ver `ARCHITECTURE.md` para detalhes.

---

## Próximos passos

- [ ] Autenticação por senha (JWT)
- [ ] Histórico persistente (SQLite via repositório existente)
- [ ] Suporte a voz (Whisper para speech-to-text)
- [ ] Integração com Home Assistant
- [ ] Múltiplas conversas / sessões
- [ ] App mobile (Flutter ou React Native)
- [ ] Suporte a imagens (modelos multimodais)
