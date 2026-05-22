# Arquitetura do Jarvis

Este documento explica como o projeto está estruturado, por que cada decisão foi tomada e como evoluir o código sem quebrar o que já funciona.

---

## Visão geral — Clean Architecture

```
┌────────────────────────────────────────────────────────┐
│                    Interface (HTTP)                     │
│         routers · schemas · middleware · DI             │
├────────────────────────────────────────────────────────┤
│                   Application Layer                     │
│              use cases · DTOs                           │
├────────────────────────────────────────────────────────┤
│                    Domain Layer                         │
│         entities · ports (interfaces) · exceptions      │
├────────────────────────────────────────────────────────┤
│                 Infrastructure Layer                    │
│         ollama gateway · persistence · settings         │
└────────────────────────────────────────────────────────┘
```

**Regra de dependência:** as setas apontam sempre para dentro.  
Domínio não importa nada. Aplicação importa só o domínio. Infraestrutura implementa as interfaces do domínio. Interface HTTP usa a aplicação e injeta a infraestrutura.

---

## Camadas em detalhe

### 1. Domain — `backend/domain/`

O núcleo da aplicação. **Não depende de nenhuma biblioteca externa** — nem FastAPI, nem httpx, nem Pydantic.

| Arquivo | Responsabilidade |
|---|---|
| `entities/message.py` | Entidade `Message` com `Role` (user/assistant/system). Imutável (`frozen=True`). |
| `entities/conversation.py` | Agrega mensagens + system prompt. Contém `build_payload()` — única lógica de montar o histórico. |
| `entities/ai_model.py` | Value object que representa um modelo de IA disponível. |
| `ports/interfaces.py` | Contratos (`ABC`) que a infra deve implementar: `ILanguageModelGateway`, `IConversationRepository`. |
| `exceptions/errors.py` | Hierarquia de erros de domínio sem código HTTP. |

**Por que imutabilidade nas entidades?**  
`Message` é `frozen=True` — um dado criado não muda. Se precisar de uma versão modificada, use `with_content()`, que retorna uma nova instância. Isso elimina bugs de mutação acidental.

---

### 2. Application — `backend/application/`

Orquestra os casos de uso. **Conhece o domínio, não conhece HTTP nem Ollama.**

| Arquivo | Responsabilidade |
|---|---|
| `use_cases/check_health.py` | Pergunta ao gateway se o LLM está online. |
| `use_cases/list_models.py` | Lista modelos disponíveis via gateway. |
| `use_cases/stream_chat.py` | Valida entrada, monta `Conversation`, delega streaming ao gateway. |
| `dtos/chat_dtos.py` | Objetos simples (`@dataclass`) que trafegam entre camadas. Sem Pydantic. |

**Por que DTOs separados dos schemas HTTP?**  
Os schemas Pydantic (camada de interface) validam o formato JSON da requisição. Os DTOs são o formato interno — se a API mudar de JSON para gRPC, os use cases não precisam mudar.

**Por que os use cases recebem dependências pelo construtor?**  
Injeção de dependência pelo construtor (constructor injection) é o padrão mais testável: em testes unitários, você passa mocks diretamente sem precisar de nenhum framework de DI.

```python
# Teste unitário sem FastAPI, sem Ollama, sem rede:
gateway_mock = FakeLLMGateway(response="olá!")
use_case = StreamChatUseCase(gateway_mock, FakeRepo(), "system prompt")
result = await use_case.execute(request_dto)
```

---

### 3. Infrastructure — `backend/infrastructure/`

Implementa os contratos definidos pelo domínio. **Conhece os detalhes técnicos — httpx, JSON, Ollama API.**

#### `infrastructure/ollama/`

```
client.py   →  chamadas HTTP brutas ao Ollama (get_tags, post_chat, stream_chat)
gateway.py  →  implementa ILanguageModelGateway usando o client
settings.py →  variáveis de ambiente via pydantic-settings
```

**Separação client / gateway:**  
`OllamaHttpClient` só sabe fazer HTTP. `OllamaGateway` só sabe traduzir domínio ↔ Ollama. Se a API do Ollama mudar, só o client muda. Se a interface de domínio mudar, só o gateway muda.

#### `infrastructure/persistence/`

```
memory_repository.py  →  implementa IConversationRepository em memória (dict)
```

Para adicionar persistência real, crie `sqlite_repository.py` implementando a mesma interface e atualize o container de DI. Nenhum use case muda.

---

### 4. Interface — `backend/interface/`

Adaptadores de entrada. **Conhece HTTP, Pydantic e os use cases. Não conhece Ollama.**

#### `interface/http/schemas/`

Schemas Pydantic com validação de entrada (ex: `last_must_be_user`) e serialização de saída. Separados dos DTOs internos.

#### `interface/http/routers/`

Routers FastAPI enxutos:

```
health_router.py  →  GET /health, GET /
models_router.py  →  GET /models
chat_router.py    →  POST /chat (streaming SSE e resposta completa)
```

**Cada router só faz:**
1. Recebe a requisição HTTP
2. Converte schema → DTO
3. Chama o use case
4. Converte resultado → resposta HTTP
5. Trata exceções de domínio → HTTP status codes

**O envelope SSE vive aqui** (`_token_to_sse`), pois é um detalhe de protocolo HTTP, não de negócio.

#### `interface/http/dependencies.py`

Container de injeção de dependência. **Único arquivo que importa de todas as camadas.**

```python
# Trocar Ollama por OpenAI: apenas aqui
def _get_llm_gateway() -> ILanguageModelGateway:
    return OpenAIGateway(OpenAIClient(...))  # nova linha
```

#### `interface/middleware/`

`RequestLoggingMiddleware` — loga método, path, status e latência de cada request.

---

### 5. App factory — `backend/app.py`

Cria o `FastAPI`, registra middlewares, inclui routers e monta o frontend estático.  
O frontend é servido pelo Uvicorn via `StaticFiles` — elimina a necessidade de `python -m http.server`.

---

## Fluxo de uma requisição

```
POST /chat
  │
  ▼
[RequestLoggingMiddleware]          ← registra o request
  │
  ▼
chat_router.chat()                  ← valida schema Pydantic
  │  converte ChatRequestSchema → ChatRequestDTO
  ▼
StreamChatUseCase.execute()         ← aplica regras de negócio
  │  cria Conversation, valida mensagem, monta payload
  ▼
OllamaGateway.stream_chat()         ← traduz domínio → Ollama
  │
  ▼
OllamaHttpClient.stream_chat()      ← faz a chamada HTTP real
  │  yields dicts JSON do Ollama
  ▼
OllamaGateway (filtra tokens)       ← yields strings puras
  │
  ▼
chat_router._token_to_sse()         ← envolve em "data: ...\n\n"
  │
  ▼
StreamingResponse                   ← SSE para o browser
```

---

## Frontend — `frontend/`

Separado em três arquivos com responsabilidades claras:

| Arquivo | Responsabilidade |
|---|---|
| `index.html` | Markup semântico. Sem lógica inline — nenhum `onclick="..."`. |
| `style.css` | Design system completo via CSS custom properties. |
| `app.js` | Módulos via padrão IIFE/closure sem bundler necessário. |

### Módulos do `app.js`

```
Config      →  URL base da API (auto-detecta localhost vs rede)
API         →  funções que chamam o backend (health, models, chatStream)
ChatState   →  histórico e estado da conversa (model, isStreaming)
UI          →  todas as manipulações de DOM centralizadas
App         →  orquestra eventos e inicialização
readSSEStream → parser de SSE reutilizável
```

**Sem frameworks, sem bundler.** O JS funciona direto no browser — essencial para rodar em qualquer dispositivo da rede sem servidor de desenvolvimento.

---

## Como adicionar funcionalidades

### Novo provedor de LLM (ex: OpenAI)

1. Crie `backend/infrastructure/openai/gateway.py` implementando `ILanguageModelGateway`
2. Em `backend/interface/http/dependencies.py`, troque `_get_llm_gateway()` para retornar o novo gateway
3. Adicione as configurações em `backend/infrastructure/openai/settings.py`

### Persistência de conversas (SQLite)

1. Crie `backend/infrastructure/persistence/sqlite_repository.py` implementando `IConversationRepository`
2. Em `dependencies.py`, troque `_get_conversation_repo()` para retornar o novo repositório
3. Nenhum use case ou router muda

### Novo endpoint (ex: `/summarize`)

1. Crie o use case em `backend/application/use_cases/summarize.py`
2. Crie o schema em `backend/interface/http/schemas/`
3. Crie o router em `backend/interface/http/routers/summarize_router.py`
4. Registre o router em `backend/app.py`
5. Adicione o factory em `dependencies.py`

### Autenticação

Adicione um middleware em `backend/interface/middleware/auth_middleware.py` e registre em `app.py`. Os use cases não precisam saber que existe autenticação.

---

## Princípios aplicados

| Princípio | Onde |
|---|---|
| **SRP** — responsabilidade única | Cada classe/módulo faz uma coisa |
| **OCP** — aberto/fechado | Novo provedor: nova classe, sem editar existentes |
| **LSP** — substituição de Liskov | `OllamaGateway` substitui qualquer `ILanguageModelGateway` |
| **ISP** — segregação de interfaces | `ILanguageModelGateway` e `IConversationRepository` separadas |
| **DIP** — inversão de dependência | Use cases dependem de interfaces, não de Ollama |
| **Ports & Adapters** | Domain define ports; Infrastructure implementa adapters |
| **Imutabilidade** | `Message` e `AIModel` são `frozen=True` |
| **Constructor injection** | Facilita testes unitários sem mocks de framework |
