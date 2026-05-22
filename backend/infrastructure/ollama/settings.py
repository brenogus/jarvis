"""
Configurações do adaptador Ollama — lidas de variáveis de ambiente ou .env.
Isoladas aqui para que a troca de provedor não exija mudanças em outras camadas.
"""
from pydantic_settings import BaseSettings


class OllamaSettings(BaseSettings):
    OLLAMA_URL:            str = "http://localhost:11434"
    OLLAMA_DEFAULT_MODEL:  str = "llama3.2"
    OLLAMA_HEALTH_TIMEOUT: int = 5
    OLLAMA_MODELS_TIMEOUT: int = 10
    OLLAMA_CHAT_TIMEOUT:   int = 120

    SYSTEM_PROMPT: str = (
        "Você é Jarvis, um assistente pessoal inteligente rodando localmente.\n"
        "Responda sempre em português, de forma clara e direta.\n"
        "Você pode ajudar com tarefas do dia a dia, responder perguntas, escrever textos, "
        "explicar conceitos e muito mais.\n"
        "Seja conciso mas completo. Quando não souber algo, diga honestamente."
    )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"
