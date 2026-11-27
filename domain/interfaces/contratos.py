"""Interfaces (Classes Abstratas) que definem os contratos do sistema Johann."""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional


class ISerializavel(ABC):
    """Contrato para qualquer objeto de domínio que pode ser convertido em dicionário/JSON."""

    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Serializa o objeto para um dicionário compatível com JSON."""

    @classmethod
    @abstractmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ISerializavel":
        """Reconstrói o objeto a partir de um dicionário."""


class IRolador(ABC):
    """Contrato para motores de rolagem de dados (permite injeção de mock em testes)."""

    @abstractmethod
    def rolar_dado(self, faces: int) -> int:
        """Retorna um valor inteiro aleatório entre 1 e faces."""


class IRepositorioPersonagem(ABC):
    """Contrato de persistência para fichas de personagem (SQLite, JSON, Nuvem, etc.)."""

    @abstractmethod
    def salvar(self, personagem: Any) -> str:
        """Salva ou atualiza uma ficha de personagem."""

    @abstractmethod
    def carregar(self, nome: str) -> Optional[Any]:
        """Carrega uma ficha de personagem pelo nome."""

    @abstractmethod
    def listar_nomes(self) -> List[str]:
        """Retorna a lista de nomes de personagens salvos."""

    @abstractmethod
    def deletar(self, nome: str) -> bool:
        """Remove uma ficha pelo nome."""


class IRepositorioMagia(ABC):
    """Contrato de persistência para o grimório de magias customizadas."""

    @abstractmethod
    def salvar(self, personagem_nome: str, magia: Any) -> None:
        """Salva ou atualiza uma magia vinculada a um personagem."""

    @abstractmethod
    def listar_por_personagem(self, personagem_nome: str) -> List[Any]:
        """Lista todas as magias associadas a um personagem."""

    @abstractmethod
    def deletar(self, magia_id: str) -> bool:
        """Remove uma magia pelo seu identificador."""


class IOficio(ABC):
    """Contrato para sistemas de ofício (Alquimia, Colheita, Forja, Mineração)."""

    @property
    @abstractmethod
    def nome(self) -> str:
        """Nome do ofício."""

    @abstractmethod
    def executar(self, personagem: Any, **kwargs: Any) -> Dict[str, Any]:
        """Executa o teste do ofício, aplica custos/fadiga e retorna o relatório."""
