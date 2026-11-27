"""Modelos de Armaduras, Pontos de Forja, Debuffs por Arquétipo e Defesa Passiva."""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Tuple

from domain.enums.sistema_enums import TierArmadura, ArquetipoTipo
from domain.interfaces.contratos import ISerializavel


TIER_CONFIG: Dict[TierArmadura, Tuple[int, int]] = {
    # Tier -> (Bonus Base Defesa, Pontos de Forja)
    TierArmadura.NENHUMA: (0, 0),
    TierArmadura.LEVE: (3, 3),
    TierArmadura.MEDIA: (5, 6),
    TierArmadura.PESADA: (9, 10),
}


@dataclass(frozen=True)
class MelhoriaForja:
    id: str
    nome: str
    custo_pf: int
    descricao: str
    bonus_defesa: int = 0
    bonus_pv: int = 0
    reducao_dano_fisico: int = 0
    maximo_por_armadura: int = 10


CATALOGO_MELHORIAS_FORJA: Dict[str, MelhoriaForja] = {
    "defesa_passiva": MelhoriaForja("defesa_passiva", "+1 Defesa Passiva", 1, "Adiciona +1 na Defesa Passiva (acumulável).", bonus_defesa=1),
    "acolchoamento": MelhoriaForja("acolchoamento", "Acolchoamento Tático", 2, "+5 de PV Máximo ou bônus em Bloqueio/Esquiva.", bonus_pv=5),
    "bolsos_secretos": MelhoriaForja("bolsos_secretos", "Bolsos Secretos", 2, "Permite sacar e usar consumíveis como Ação Livre.", maximo_por_armadura=2),
    "absorcao_elemental": MelhoriaForja("absorcao_elemental", "Absorção Elemental", 3, "Reduz à metade o dano de 1 elemento específico (máx. 1).", maximo_por_armadura=1),
    "placas_reforcadas": MelhoriaForja("placas_reforcadas", "Placas Reforçadas", 4, "Reduz diretamente o dano físico recebido (-2 RD).", reducao_dano_fisico=2, maximo_por_armadura=2),
}


@dataclass
class DebuffArmadura:
    titulo: str
    descricao: str
    zera_agi_defesa: bool = False
    penalidade_agi: int = 0
    custo_extra_ka: int = 0
    desvantagem_ocultismo: bool = False
    desvantagem_furtividade: bool = False
    desvantagem_fisica: bool = False


@dataclass
class Armadura(ISerializavel):
    """Armadura modular com Pontos de Forja e validação de orçamento."""
    nome: str = "Vestimenta Comum"
    tier: TierArmadura = TierArmadura.NENHUMA
    melhorias_ids: List[str] = field(default_factory=list)
    elemento_absorcao: str = ""

    @property
    def bonus_base_defesa(self) -> int:
        return TIER_CONFIG[self.tier][0]

    @property
    def pontos_forja_totais(self) -> int:
        return TIER_CONFIG[self.tier][1]

    @property
    def pontos_forja_gastos(self) -> int:
        return sum(
            CATALOGO_MELHORIAS_FORJA[m].custo_pf
            for m in self.melhorias_ids
            if m in CATALOGO_MELHORIAS_FORJA
        )

    @property
    def pontos_forja_restantes(self) -> int:
        return self.pontos_forja_totais - self.pontos_forja_gastos

    @property
    def bonus_defesa_forja(self) -> int:
        return sum(
            CATALOGO_MELHORIAS_FORJA[m].bonus_defesa
            for m in self.melhorias_ids
            if m in CATALOGO_MELHORIAS_FORJA
        )

    @property
    def bonus_pv_forja(self) -> int:
        return sum(
            CATALOGO_MELHORIAS_FORJA[m].bonus_pv
            for m in self.melhorias_ids
            if m in CATALOGO_MELHORIAS_FORJA
        )

    def adicionar_melhoria(self, melhoria_id: str) -> Tuple[bool, str]:
        if melhoria_id not in CATALOGO_MELHORIAS_FORJA:
            return False, "Melhoria inexistente."
        mel = CATALOGO_MELHORIAS_FORJA[melhoria_id]
        if self.melhorias_ids.count(melhoria_id) >= mel.maximo_por_armadura:
            return False, f"Limite atingido para {mel.nome} (máx. {mel.maximo_por_armadura})."
        if mel.custo_pf > self.pontos_forja_restantes:
            return False, f"Pontos de Forja insuficientes (necessário {mel.custo_pf}, restante {self.pontos_forja_restantes})."
        self.melhorias_ids.append(melhoria_id)
        return True, f"Melhoria '{mel.nome}' instalada com sucesso."

    def remover_melhoria(self, melhoria_id: str) -> bool:
        if melhoria_id in self.melhorias_ids:
            self.melhorias_ids.remove(melhoria_id)
            return True
        return False

    def obter_debuff(self, arquetipo: ArquetipoTipo) -> DebuffArmadura:
        """Retorna o Debuff Fixo baseado no cruzamento Arquétipo x Tier de Armadura."""
        if self.tier == TierArmadura.NENHUMA:
            return DebuffArmadura("Sem Penalidade", "Mobilidade livre, sem proteção estrutural.")

        is_conjurador = arquetipo in (
            ArquetipoTipo.CONJURADOR_MAGO,
            ArquetipoTipo.CONJURADOR_FEITICEIRO,
            ArquetipoTipo.CONJURADOR_BRUXO,
        )

        if self.tier == TierArmadura.LEVE:
            if is_conjurador:
                return DebuffArmadura("Fragilidade Física", "Proteção mínima; tecido não absorve impactos pesados.")
            return DebuffArmadura("Ruído Tático", "Equipamentos de combate geram leve ruído em ambientes silenciosos.")

        if self.tier == TierArmadura.MEDIA:
            if is_conjurador:
                return DebuffArmadura("Sobrecarga Arcana", "Peso interfere no fluxo de Ka (+1 Ka em magias).", custo_extra_ka=1)
            if arquetipo == ArquetipoTipo.ATIRADOR:
                return DebuffArmadura("Restrição Balística", "-2 em Agilidade para manobras de posicionamento.", penalidade_agi=2)
            return DebuffArmadura("Penalidade de Carga", "-1 de penalidade de carga; mobilidade moderadamente restrita.", penalidade_agi=1)

        # TierArmadura.PESADA
        if is_conjurador:
            return DebuffArmadura(
                "Prisão Mágica",
                "+3 no custo de Ka de todas as magias e Desvantagem em Ocultismo.",
                custo_extra_ka=3,
                desvantagem_ocultismo=True,
            )
        if arquetipo == ArquetipoTipo.ATIRADOR:
            return DebuffArmadura(
                "Tiro Estático",
                "Desvantagem em Furtividade e -2 em Agilidade.",
                penalidade_agi=2,
                desvantagem_furtividade=True,
            )
        if arquetipo == ArquetipoTipo.LINHA_DE_FRENTE:
            return DebuffArmadura(
                "Fortaleza Estática",
                "Zera contribuição de AGI na Defesa; Desvantagem em Atletismo e Acrobacia.",
                zera_agi_defesa=True,
                desvantagem_fisica=True,
            )
        return DebuffArmadura(
            "Sobrecarga Logística",
            "Mobilidade severamente restrita; penalidade em testes físicos.",
            penalidade_agi=2,
            desvantagem_fisica=True,
        )

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nome": self.nome,
            "tier": self.tier.value,
            "melhorias_ids": list(self.melhorias_ids),
            "elemento_absorcao": self.elemento_absorcao,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Armadura":
        return cls(
            nome=data.get("nome", "Vestimenta Comum"),
            tier=TierArmadura(data.get("tier", TierArmadura.NENHUMA.value)),
            melhorias_ids=list(data.get("melhorias_ids", [])),
            elemento_absorcao=data.get("elemento_absorcao", ""),
        )
