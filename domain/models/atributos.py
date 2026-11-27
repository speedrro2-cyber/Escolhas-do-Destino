"""Modelos de Atributos, Recursos Vitais e Status Vital."""
from dataclasses import dataclass
from typing import Dict, Any

from domain.enums.sistema_enums import AtributoTipo
from domain.interfaces.contratos import ISerializavel


@dataclass
class Atributos(ISerializavel):
    """Os cinco atributos fundamentais do personagem."""
    forca: int = 1
    agilidade: int = 1
    intelecto: int = 1
    vigor: int = 1
    presenca: int = 1

    def obter(self, tipo: AtributoTipo, nivel_fadiga: int = 0) -> int:
        """Retorna o valor efetivo do atributo, considerando penalidade de Fadiga (-1 físicos)."""
        base = getattr(self, tipo.value)
        if nivel_fadiga > 0 and tipo in (
            AtributoTipo.FORCA,
            AtributoTipo.VIGOR,
            AtributoTipo.AGILIDADE,
        ):
            return max(0, base - nivel_fadiga)
        return max(0, base)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "forca": self.forca,
            "agilidade": self.agilidade,
            "intelecto": self.intelecto,
            "vigor": self.vigor,
            "presenca": self.presenca,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Atributos":
        return cls(
            forca=int(data.get("forca", 1)),
            agilidade=int(data.get("agilidade", 1)),
            intelecto=int(data.get("intelecto", 1)),
            vigor=int(data.get("vigor", 1)),
            presenca=int(data.get("presenca", 1)),
        )


@dataclass
class Recurso(ISerializavel):
    """Representa um recurso vital (PV, Ka ou Sanidade)."""
    atual: int
    maximo: int

    def gastar(self, quantidade: int) -> int:
        """Subtrai do valor atual sem ficar negativo e retorna o valor restante."""
        self.atual = max(0, self.atual - max(0, quantidade))
        return self.atual

    def recuperar(self, quantidade: int) -> int:
        """Recupera até o limite máximo."""
        self.atual = min(self.maximo, self.atual + max(0, quantidade))
        return self.atual

    def reduzir_maximo(self, quantidade: int) -> int:
        """Reduz o limite máximo (usado em Corrupção do Vazio / Grau Extremo)."""
        self.maximo = max(0, self.maximo - max(0, quantidade))
        self.atual = min(self.atual, self.maximo)
        return self.maximo

    def to_dict(self) -> Dict[str, Any]:
        return {"atual": self.atual, "maximo": self.maximo}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Recurso":
        return cls(
            atual=int(data.get("atual", 0)),
            maximo=int(data.get("maximo", 0)),
        )


@dataclass
class StatusVital(ISerializavel):
    """Agrupa Pontos de Vida (PV), Pontos de Ka, Sanidade (SAN) e Fadiga."""
    pv: Recurso
    ka: Recurso
    sanidade: Recurso
    nivel_fadiga: int = 0

    def aplicar_custo_metade_ka_oficio(self) -> bool:
        """Regra de Colheita e Mineração: gasta metade do Ka atual.
        Retorna True se chegou a zero e aplicou Fadiga (-1 atributos físicos).
        """
        custo = max(1, self.ka.atual // 2) if self.ka.atual > 0 else 1
        self.ka.gastar(custo)
        if self.ka.atual <= 0:
            self.nivel_fadiga = max(1, self.nivel_fadiga)
            return True
        return False

    def descansar(self) -> None:
        """Restaura recursos e limpa fadiga em um descanso completo."""
        self.pv.atual = self.pv.maximo
        self.ka.atual = self.ka.maximo
        self.nivel_fadiga = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "pv": self.pv.to_dict(),
            "ka": self.ka.to_dict(),
            "sanidade": self.sanidade.to_dict(),
            "nivel_fadiga": self.nivel_fadiga,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "StatusVital":
        return cls(
            pv=Recurso.from_dict(data.get("pv", {"atual": 10, "maximo": 10})),
            ka=Recurso.from_dict(data.get("ka", {"atual": 5, "maximo": 5})),
            sanidade=Recurso.from_dict(data.get("sanidade", {"atual": 10, "maximo": 10})),
            nivel_fadiga=int(data.get("nivel_fadiga", 0)),
        )
