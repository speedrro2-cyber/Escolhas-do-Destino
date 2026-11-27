"""Modelos de Perícia e Ficha completa com todas as perícias do sistema."""
from dataclasses import dataclass, field
from typing import Dict, Any, Tuple

from domain.enums.sistema_enums import AtributoTipo
from domain.interfaces.contratos import ISerializavel


# Mapeamento oficial (chave -> (Nome Exibição, Atributo Base))
CATALOGO_PERICIAS: Dict[str, Tuple[str, AtributoTipo]] = {
    "acrobacia": ("Acrobacia", AtributoTipo.AGILIDADE),
    "adestramento": ("Adestramento", AtributoTipo.PRESENCA),
    "artes": ("Artes", AtributoTipo.PRESENCA),
    "atletismo": ("Atletismo", AtributoTipo.FORCA),
    "atualidades": ("Atualidades", AtributoTipo.INTELECTO),
    "ciencias": ("Ciências", AtributoTipo.INTELECTO),
    "crime": ("Crime", AtributoTipo.AGILIDADE),
    "diplomacia": ("Diplomacia", AtributoTipo.PRESENCA),
    "enganacao": ("Enganação", AtributoTipo.PRESENCA),
    "fortitude": ("Fortitude", AtributoTipo.VIGOR),
    "furtividade": ("Furtividade", AtributoTipo.AGILIDADE),
    "iniciativa": ("Iniciativa", AtributoTipo.AGILIDADE),
    "intimidacao": ("Intimidação", AtributoTipo.PRESENCA),
    "intuicao": ("Intuição", AtributoTipo.PRESENCA),
    "investigacao": ("Investigação", AtributoTipo.INTELECTO),
    "luta": ("Luta", AtributoTipo.AGILIDADE),
    "medicina": ("Medicina", AtributoTipo.INTELECTO),
    "ocultismo": ("Ocultismo", AtributoTipo.INTELECTO),
    "percepcao": ("Percepção", AtributoTipo.PRESENCA),
    "pilotagem": ("Pilotagem", AtributoTipo.AGILIDADE),
    "pontaria": ("Pontaria", AtributoTipo.AGILIDADE),
    "prestidigitacao": ("Prestidigitação", AtributoTipo.AGILIDADE),
    "profissao": ("Profissão", AtributoTipo.INTELECTO),
    "reflexos": ("Reflexos", AtributoTipo.AGILIDADE),
    "religiao": ("Religião", AtributoTipo.PRESENCA),
    "sobrevivencia": ("Sobrevivência", AtributoTipo.INTELECTO),
    "tatica": ("Tática", AtributoTipo.INTELECTO),
    "tecnologia": ("Tecnologia", AtributoTipo.INTELECTO),
    "vontade": ("Vontade", AtributoTipo.PRESENCA),
}


@dataclass
class Pericia(ISerializavel):
    """Perícia individual com bônus inato racial e progressão escalonada de pontos."""
    chave: str
    nome: str
    atributo_base: AtributoTipo
    bonus_inato: int = 0
    pontos_gastos: int = 0
    valor_override: int | None = None

    @property
    def treinada(self) -> bool:
        return self.pontos_gastos > 0 or self.bonus_inato > 0 or (self.valor_override or 0) > 0

    @property
    def valor_total(self) -> int:
        """Calcula o nível efetivo da perícia.
        Regra de escalonamento de pontos gastos:
        - Patamar 1 (níveis 1 a 6): 1 ponto por nível.
        - Patamar 2 (níveis 7 a 10): 2 pontos por nível.
        - Patamar 3 (níveis 11+): 3 pontos por nível.
        """
        if self.valor_override is not None:
            return max(0, self.valor_override)

        pts = self.pontos_gastos
        bonus_treino = 0

        # Até +6: custo 1 por nível
        nivel1 = min(pts, 6)
        bonus_treino += nivel1
        pts -= nivel1

        # De +7 a +10 (4 níveis): custo 2 por nível (8 pontos)
        if pts > 0:
            nivel2 = min(pts // 2, 4)
            bonus_treino += nivel2
            pts -= nivel2 * 2

        # De +11 em diante: custo 3 por nível
        if pts > 0:
            bonus_treino += pts // 3

        return self.bonus_inato + bonus_treino

    def definir_valor_direto(self, valor: int) -> None:
        self.valor_override = max(0, int(valor))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chave": self.chave,
            "bonus_inato": self.bonus_inato,
            "pontos_gastos": self.pontos_gastos,
            "valor_override": self.valor_override,
            "valor_total": self.valor_total,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Pericia":
        chave = data["chave"]
        nome, attr = CATALOGO_PERICIAS[chave]
        return cls(
            chave=chave,
            nome=nome,
            atributo_base=attr,
            bonus_inato=int(data.get("bonus_inato", 0)),
            pontos_gastos=int(data.get("pontos_gastos", 0)),
            valor_override=data.get("valor_override"),
        )


@dataclass
class FichaPericias(ISerializavel):
    """Gerencia o conjunto completo de perícias de um personagem."""
    itens: Dict[str, Pericia] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.itens:
            self.itens = {
                chave: Pericia(chave=chave, nome=nome, atributo_base=attr)
                for chave, (nome, attr) in CATALOGO_PERICIAS.items()
            }

    def obter(self, chave: str) -> Pericia:
        return self.itens[chave]

    def to_dict(self) -> Dict[str, Any]:
        return {chave: per.to_dict() for chave, per in self.itens.items()}

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FichaPericias":
        ficha = cls()
        for chave, per_data in data.items():
            if chave in ficha.itens:
                per_data_copy = dict(per_data)
                per_data_copy["chave"] = chave
                ficha.itens[chave] = Pericia.from_dict(per_data_copy)
        return ficha
