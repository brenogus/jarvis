/**
 * Jarvis — Frontend App
 *
 * Módulos:
 *  - Config       : URL base da API
 *  - API          : funções que falam com o backend
 *  - UI           : manipulação de DOM
 *  - ChatState    : histórico de conversa
 *  - App          : orquestração e eventos
 */

/* ── Config ─────────────────────────────────────────────────────────────────── */
const Config = (() => {
  // Sempre usa a mesma origem da página — funciona tanto em localhost
  // quanto acessando pelo IP na rede local (ex: 192.168.x.x:8000).
  const BASE = `${window.location.protocol}//${window.location.host}`;
  return { BASE };
})();


/* ── API ─────────────────────────────────────────────────────────────────────── */
const API = {
  async health() {
    const res = await fetch(`${Config.BASE}/health`, {
      signal: AbortSignal.timeout(5_000),
    });
    return res.json();
  },

  async models() {
    const res = await fetch(`${Config.BASE}/models`, {
      signal: AbortSignal.timeout(8_000),
    });
    return res.json();
  },

  /**
   * Envia o histórico e retorna um ReadableStream de SSE.
   * @param {Array<{role:string, content:string}>} messages
   * @param {string} model
   * @returns {Promise<ReadableStreamDefaultReader>}
   */
  async chatStream(messages, model) {
    const res = await fetch(`${Config.BASE}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ messages, model, stream: true }),
    });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return res.body.getReader();
  },
};


/* ── ChatState ───────────────────────────────────────────────────────────────── */
const ChatState = (() => {
  let history = [];
  let currentModel = '';
  let streaming = false;

  return {
    get history()      { return history; },
    get model()        { return currentModel; },
    get isStreaming()  { return streaming; },
    setModel(m)        { currentModel = m; },
    setStreaming(v)    { streaming = v; },
    push(msg)          { history.push(msg); },
    clear()            { history = []; },
  };
})();


/* ── UI ──────────────────────────────────────────────────────────────────────── */
const UI = (() => {
  const $ = id => document.getElementById(id);

  const els = {
    messages:    $('messages'),
    emptyState:  $('empty-state'),
    input:       $('user-input'),
    sendBtn:     $('send-btn'),
    statusDot:   $('status-dot'),
    statusText:  $('status-text'),
    modelSelect: $('model-select'),
    clearBtn:    $('clear-btn'),
  };

  function setStatus(online) {
    els.statusDot.className = `dot ${online ? 'online' : 'offline'}`;
    els.statusText.textContent = online ? 'online' : 'offline';
  }

  function setOllamaStatus(ollamaState) {
    if (ollamaState === 'online') {
      els.statusDot.className = 'dot online';
      els.statusText.textContent = 'online';
    } else {
      els.statusDot.className = 'dot offline';
      els.statusText.textContent = 'ollama offline';
    }
  }

  function populateModels(models) {
    els.modelSelect.innerHTML = '';
    if (!models.length) {
      els.modelSelect.innerHTML = '<option value="">nenhum modelo</option>';
      return;
    }
    models.forEach(m => {
      const opt = document.createElement('option');
      opt.value = m;
      opt.textContent = m;
      els.modelSelect.appendChild(opt);
    });
    ChatState.setModel(models[0]);
  }

  function hideEmpty() {
    els.emptyState.style.display = 'none';
  }

  function showEmpty() {
    els.emptyState.style.display = '';
    els.messages.appendChild(els.emptyState);
  }

  /**
   * Adiciona uma bolha de mensagem.
   * @param {'user'|'assistant'} role
   * @param {string} content
   * @param {boolean} streaming  — se true, mostra animação de digitação
   * @returns {HTMLElement}  referência ao elemento de conteúdo (para atualizar depois)
   */
  function addMessage(role, content, streaming = false) {
    hideEmpty();

    const wrap = document.createElement('div');
    wrap.className = 'message-wrap';

    const msg = document.createElement('div');
    msg.className = `message ${role}`;

    const avatar = document.createElement('div');
    avatar.className = `msg-avatar ${role}`;
    avatar.textContent = role === 'user' ? 'vc' : 'ai';

    const body = document.createElement('div');
    body.className = 'msg-body';

    const roleLabel = document.createElement('div');
    roleLabel.className = 'msg-role';
    roleLabel.textContent = role === 'user' ? 'você' : 'jarvis';

    const contentEl = document.createElement('div');
    contentEl.className = 'msg-content';

    if (streaming) {
      contentEl.classList.add('thinking');
      contentEl.innerHTML = `aguardando resposta <div class="typing-dots"><span></span><span></span><span></span></div>`;
    } else {
      contentEl.textContent = content;
    }

    body.append(roleLabel, contentEl);
    msg.append(avatar, body);
    wrap.appendChild(msg);
    els.messages.appendChild(wrap);
    els.messages.scrollTop = els.messages.scrollHeight;

    return contentEl;
  }

  function scrollToBottom() {
    els.messages.scrollTop = els.messages.scrollHeight;
  }

  function clearMessages() {
    els.messages.innerHTML = '';
    showEmpty();
  }

  function setSendDisabled(val) {
    els.sendBtn.disabled = val;
  }

  function autoResizeInput() {
    els.input.style.height = 'auto';
    els.input.style.height = Math.min(els.input.scrollHeight, 160) + 'px';
  }

  function getInputValue() { return els.input.value.trim(); }
  function clearInput()    { els.input.value = ''; autoResizeInput(); }
  function focusInput()    { els.input.focus(); }

  return {
    els,
    setStatus,
    setOllamaStatus,
    populateModels,
    addMessage,
    scrollToBottom,
    clearMessages,
    setSendDisabled,
    autoResizeInput,
    getInputValue,
    clearInput,
    focusInput,
  };
})();


/* ── SSE parser ──────────────────────────────────────────────────────────────── */
/**
 * Lê um ReadableStream de SSE e chama `onToken` a cada token recebido.
 * @param {ReadableStreamDefaultReader} reader
 * @param {(token: string) => void} onToken
 * @returns {Promise<void>}
 */
async function readSSEStream(reader, onToken) {
  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop(); // guarda linha incompleta para o próximo chunk

    for (const line of lines) {
      if (!line.startsWith('data: ')) continue;
      const payload = line.slice(6);
      if (payload === '[DONE]') return;
      try {
        const data = JSON.parse(payload);
        if (data.token) onToken(data.token);
      } catch {
        // linha malformada — ignora
      }
    }
  }
}


/* ── App ─────────────────────────────────────────────────────────────────────── */
const App = (() => {
  async function init() {
    await checkHealth();
    await loadModels();
    setInterval(checkHealth, 15_000);
  }

  async function checkHealth() {
    try {
      const data = await API.health();
      UI.setOllamaStatus(data.llm_provider);
    } catch {
      UI.els.statusDot.className = 'dot offline';
      UI.els.statusText.textContent = 'api offline';
    }
  }

  async function loadModels() {
    try {
      const data = await API.models();
      UI.populateModels(data.models ?? []);
    } catch {
      UI.populateModels(['llama3.2']);
      ChatState.setModel('llama3.2');
    }
  }

  async function sendMessage() {
    const text = UI.getInputValue();
    if (!text || ChatState.isStreaming) return;

    ChatState.setStreaming(true);
    UI.setSendDisabled(true);
    UI.clearInput();

    UI.addMessage('user', text);
    ChatState.push({ role: 'user', content: text });

    const contentEl = UI.addMessage('assistant', '', true);
    let fullResponse = '';

    try {
      const reader = await API.chatStream(
        ChatState.history,
        ChatState.model || 'llama3.2',
      );

      contentEl.classList.remove('thinking');
      contentEl.textContent = '';

      await readSSEStream(reader, token => {
        fullResponse += token;
        contentEl.textContent = fullResponse;
        UI.scrollToBottom();
      });

      if (fullResponse) {
        ChatState.push({ role: 'assistant', content: fullResponse });
      }
    } catch (err) {
      contentEl.classList.remove('thinking');
      contentEl.classList.add('error');
      contentEl.textContent = `Erro: ${err.message}. Verifique se o backend está rodando.`;
    } finally {
      ChatState.setStreaming(false);
      UI.setSendDisabled(false);
      UI.focusInput();
    }
  }

  function bindEvents() {
    // Envio via botão
    UI.els.sendBtn.addEventListener('click', sendMessage);

    // Envio via Enter (Shift+Enter = nova linha)
    UI.els.input.addEventListener('keydown', e => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });

    // Auto-resize do textarea
    UI.els.input.addEventListener('input', UI.autoResizeInput);

    // Troca de modelo
    UI.els.modelSelect.addEventListener('change', () => {
      ChatState.setModel(UI.els.modelSelect.value);
    });

    // Limpar conversa
    UI.els.clearBtn.addEventListener('click', () => {
      ChatState.clear();
      UI.clearMessages();
    });

    // Sugestões rápidas (delegação de evento — sem inline handlers no HTML)
    document.querySelectorAll('.suggestion-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        UI.els.input.value = btn.dataset.prompt;
        sendMessage();
      });
    });
  }

  return { init, bindEvents };
})();

// ── Bootstrap ──────────────────────────────────────────────────────────────────
App.bindEvents();
App.init();
