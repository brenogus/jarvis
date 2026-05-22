"""
Exceções do domínio.

Hierarquia limpa sem dependência de HTTP ou qualquer framework.
Camadas superiores fazem o mapeamento para os códigos de erro corretos.
"""


class JarvisDomainError(Exception):
    """Base de todas as exceções de domínio."""


class ModelUnavailableError(JarvisDomainError):
    """Levantada quando o gateway de LLM está inacessível."""

    def __init__(self, provider: str = "LLM") -> None:
        super().__init__(f"Provedor '{provider}' está indisponível no momento.")
        self.provider = provider


class ModelNotFoundError(JarvisDomainError):
    """Levantada quando o modelo solicitado não existe no provedor."""

    def __init__(self, model: str) -> None:
        super().__init__(f"Modelo '{model}' não encontrado.")
        self.model = model


class EmptyMessageError(JarvisDomainError):
    """Levantada quando uma mensagem vazia é enviada."""

    def __init__(self) -> None:
        super().__init__("A mensagem não pode ser vazia.")


class ConversationNotFoundError(JarvisDomainError):
    """Levantada quando uma conversa não existe no repositório."""

    def __init__(self, conversation_id: str) -> None:
        super().__init__(f"Conversa '{conversation_id}' não encontrada.")
        self.conversation_id = conversation_id
