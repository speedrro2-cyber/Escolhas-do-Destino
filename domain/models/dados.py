"""Modelos do Step System (ConjuntoDados, ResultadoRolagem e DTs Estatísticas)."""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import math
import random

from domain.enums.sistema_enums import TipoDado, EstadoRolagem
from domain.interfaces.contratos import IRolador


class RoladorPadrao(IRolador):
    """Implementação padrão usando random.randint."""

    def rolar_dado(self, faces: int) -> int:
        return random.randint(1, faces)


@dataclass
class ConjuntoDados:
    """Representa um pool de dados do Step System (ex: 1d20 + 1d8)."""
    qtd_d20: int = 0
    dado_extra: Optional[TipoDado] = None

    @classmethod
    def de_valor(cls, valor: int) -> "ConjuntoDados":
        """Converte um nível numérico (0+) em um ConjuntoDados pelo Step System.

        Progressão limpa de 6 degraus por ciclo:
        0->1d4, 1->1d6, 2->1d8, 3->1d10, 4->1d12, 5->1d20,
        6->1d20+1d4, 7->1d20+1d6, ..., 10->1d20+1d12, 11->2d20, 12->2d20+1d4...
        """
        v = max(0, int(valor))
        ciclo = v + 1
        qtd_d20 = ciclo // 6
        resto = ciclo % 6
        mapa_extra = {
            0: None,
            1: TipoDado.D4,
            2: TipoDado.D6,
            3: TipoDado.D8,
            4: TipoDado.D10,
            5: TipoDado.D12,
        }
        return cls(qtd_d20=qtd_d20, dado_extra=mapa_extra[resto])

    def notacao(self) -> str:
        partes: List[str] = []
        if self.qtd_d20 > 0:
            partes.append(f"{self.qtd_d20}d20")
        if self.dado_extra is not None:
            partes.append(self.dado_extra.notacao)
        return " + ".join(partes) if partes else "1d4"

    def maximo(self) -> int:
        total = self.qtd_d20 * 20
        if self.dado_extra is not None:
            total += self.dado_extra.value
        return total

    def minimo(self) -> int:
        total = self.qtd_d20
        if self.dado_extra is not None:
            total += 1
        return total

    def media(self) -> float:
        total = self.qtd_d20 * 10.5
        if self.dado_extra is not None:
            total += (self.dado_extra.value + 1) / 2.0
        return total

    def variancia(self) -> float:
        var = self.qtd_d20 * ((20 ** 2 - 1) / 12.0)
        if self.dado_extra is not None:
            var += ((self.dado_extra.value ** 2 - 1) / 12.0)
        return var

    def rolar(self, rolador: Optional[IRolador] = None) -> tuple[int, List[int]]:
        """Rola todos os dados do conjunto e retorna (soma, lista_de_resultados)."""
        r = rolador or RoladorPadrao()
        resultados: List[int] = []
        for _ in range(self.qtd_d20):
            resultados.append(r.rolar_dado(20))
        if self.dado_extra is not None:
            resultados.append(r.rolar_dado(self.dado_extra.value))
        return sum(resultados), resultados


@dataclass
class ResultadoRolagem:
    """Resultado completo de um teste composto (Atributo + Perícia)."""
    total_atributo: int
    total_pericia: int
    total_final: int
    maximo_possivel: int
    margem_ameaca: int
    estado: EstadoRolagem
    notacao_atributo: str
    notacao_pericia: str
    dados_atributo: List[int] = field(default_factory=list)
    dados_pericia: List[int] = field(default_factory=list)
    dt_alvo: Optional[int] = None

    @property
    def sucesso_dt(self) -> Optional[bool]:
        if self.dt_alvo is None:
            return None
        if self.estado == EstadoRolagem.FALHA_CRITICA:
            return False
        if self.estado == EstadoRolagem.SUCESSO_CRITICO:
            return True
        return self.total_final >= self.dt_alvo

    def to_dict(self) -> Dict[str, Any]:
        return {
            "total_atributo": self.total_atributo,
            "total_pericia": self.total_pericia,
            "total_final": self.total_final,
            "maximo_possivel": self.maximo_possivel,
            "margem_ameaca": self.margem_ameaca,
            "estado": self.estado.value,
            "notacao_atributo": self.notacao_atributo,
            "notacao_pericia": self.notacao_pericia,
            "dados_atributo": self.dados_atributo,
            "dados_pericia": self.dados_pericia,
            "dt_alvo": self.dt_alvo,
            "sucesso_dt": self.sucesso_dt,
        }


@dataclass
class TabelaDT:
    """Dificuldades estatísticas calculadas por Média e Desvio Padrão (DP)."""
    media: float
    desvio_padrao: float
    facil: int
    normal: int
    dificil: int
    epico: int

    @classmethod
    def calcular(cls, nivel_atributo: int, nivel_pericia: int) -> "TabelaDT":
        c_attr = ConjuntoDados.de_valor(nivel_atributo)
        c_per = ConjuntoDados.de_valor(nivel_pericia)
        media = c_attr.media() + c_per.media()
        dp = math.sqrt(c_attr.variancia() + c_per.variancia())
        dp_arred = round(dp)
        normal = round(media)
        return cls(
            media=round(media, 2),
            desvio_padrao=round(dp, 2),
            facil=max(2, normal - dp_arred),
            normal=normal,
            dificil=normal + dp_arred,
            epico=normal + 2 * dp_arred,
        )
