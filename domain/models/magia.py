"""Modelos da Engenharia Arcana (Sistema Modular de Magia por NEM e PC)."""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Tuple
import uuid

from domain.enums.sistema_enums import PrincipioKa, TipoDado
from domain.interfaces.contratos import ISerializavel


# Tabela de Orçamento por NEM: (nem_minimo, categoria, pontos_criacao, custo_ka_base)
TABELA_ORCAMENTO_NEM: List[Tuple[int, str, int, int]] = [
    (5, "Truques (Cantrips)", 5, 2),
    (15, "Magias Simples", 10, 3),
    (35, "Magias Intermediárias", 23, 9),
    (45, "Magias Avançadas", 32, 10),
    (65, "Magias Épicas", 40, 12),
    (90, "Magias Supremas / Proibidas", 64, 18),
    (100, "Além da Realidade", 100, 0),
]

# Custo de dados de dano: TipoDado -> (custo_alvo_unico, custo_area)
CUSTO_DADOS_MAGIA: Dict[TipoDado, Tuple[int, int]] = {
    TipoDado.D4: (2, 4),
    TipoDado.D6: (4, 7),
    TipoDado.D8: (6, 10),
    TipoDado.D10: (8, 14),
    TipoDado.D12: (12, 18),
    TipoDado.D20: (18, 26),
}

# Modificadores arcanos oficiais -> (nome, custo_pc, descricao)
MODIFICADORES_MAGIA: Dict[str, Tuple[str, int, str]] = {
    "alcance_curto": ("Alcance Curto (9m)", 2, "Expande o alcance de Toque para Curto."),
    "alcance_longo": ("Alcance Longo (30m)", 4, "Expande o alcance para Longo."),
    "area_linha": ("Área: Linha", 3, "Projétil em linha reta; alvos rolam Esquiva."),
    "area_cone": ("Área: Cone (3m)", 5, "Explosão cônica; alvos rolam Resistência para metade."),
    "area_esfera": ("Área: Esfera (3m)", 5, "Explosão esférica; alvos rolam Resistência para metade."),
    "sem_fogo_amigo": ("Controle (Sem Fogo Amigo)", 3, "Aliados na área não sofrem dano."),
    "execucao_rapida": ("Execução Rápida / Reação", 3, "Reduz execução para Ação Rápida ou Reação."),
    "execucao_sutil": ("Conjuração Sutil", 4, "Sem gestos ou fala."),
    "duracao_cena": ("Duração: Cena", 4, "Mantém efeito contínuo pela cena."),
    "foco_ocultista": ("Foco Ocultista (-1 Margem)", 4, "Reduz Margem de Ameaça em Ocultismo em -1 (máx. -3)."),
    "perfuracao_arcana": ("Perfuração Arcana", 4, "Ignora bônus de armaduras Leves e Médias."),
    "dano_verdadeiro": ("Dano Verdadeiro", 12, "Ignora Armadura Pesada e resistências; atinge PV/SAN diretamente."),
    "condicao_menor": ("Condição Menor", 3, "Aplica Sangramento, Lento, Caído ou Desprevenido."),
    "condicao_maior": ("Condição Maior", 9, "Aplica Atordoado, Amedrontado ou Congelado."),
    "critico_inevitavel": ("Crítico: Condição Inevitável", 6, "Em Sucesso Crítico de Ocultismo, a condição não permite resistência."),
}


def obter_orcamento_por_nem(nem: int) -> Tuple[str, int, int]:
    """Retorna (categoria, pontos_criacao, custo_ka_base) para o NEM informado."""
    categoria, pc, custo_ka = "Truques (Cantrips)", 5, 2
    for nem_min, cat, pontos, ka in TABELA_ORCAMENTO_NEM:
        if nem >= nem_min:
            categoria, pc, custo_ka = cat, pontos, ka
    return categoria, pc, custo_ka


@dataclass
class MagiaModular(ISerializavel):
    """Representa um feitiço customizado construído via Pontos de Criação."""
    nome: str
    principio: PrincipioKa
    nem_requerido: int = 5
    em_area: bool = False
    dados_dano: List[TipoDado] = field(default_factory=list)
    modificadores: List[str] = field(default_factory=list)
    execucao: str = "Padrão"
    alcance: str = "Toque"
    alvo: str = "1 ser"
    duracao: str = "Instantânea"
    resistencia: str = "Nenhuma"
    descricao: str = ""
    custo_ka_override: int | None = None
    id: str = field(default_factory=lambda: f"mag_{uuid.uuid4().hex[:8]}")

    @property
    def pontos_criacao_gastos(self) -> int:
        idx = 1 if self.em_area else 0
        custo_dados = sum(CUSTO_DADOS_MAGIA[d][idx] for d in self.dados_dano)
        custo_mods = sum(
            MODIFICADORES_MAGIA[m][1]
            for m in self.modificadores
            if m in MODIFICADORES_MAGIA
        )
        return custo_dados + custo_mods

    @property
    def orcamento_maximo_pc(self) -> int:
        return obter_orcamento_por_nem(self.nem_requerido)[1]

    @property
    def custo_ka(self) -> int:
        if self.custo_ka_override is not None:
            return self.custo_ka_override
        return obter_orcamento_por_nem(self.nem_requerido)[2]

    @property
    def reducao_margem_ameaca(self) -> int:
        """Cada Foco Ocultista reduz a margem de ameaça em 1 (até o máximo de 3)."""
        return min(3, self.modificadores.count("foco_ocultista"))

    @property
    def notacao_dano(self) -> str:
        if not self.dados_dano:
            return "Sem dano direto"
        contagem: Dict[int, int] = {}
        for d in self.dados_dano:
            contagem[d.value] = contagem.get(d.value, 0) + 1
        return " + ".join(f"{qtd}d{faces}" for faces, qtd in sorted(contagem.items(), reverse=True))

    def validar_orcamento(self) -> Tuple[bool, str]:
        gastos = self.pontos_criacao_gastos
        limite = self.orcamento_maximo_pc
        if gastos > limite:
            return False, f"Orçamento excedido: {gastos}/{limite} Pontos de Criação para NEM {self.nem_requerido}."
        return True, f"Magia válida ({gastos}/{limite} PC | Custo: {self.custo_ka} Ka)."

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "nome": self.nome,
            "principio": self.principio.value,
            "nem_requerido": self.nem_requerido,
            "em_area": self.em_area,
            "dados_dano": [d.value for d in self.dados_dano],
            "modificadores": list(self.modificadores),
            "execucao": self.execucao,
            "alcance": self.alcance,
            "alvo": self.alvo,
            "duracao": self.duracao,
            "resistencia": self.resistencia,
            "descricao": self.descricao,
            "custo_ka_override": self.custo_ka_override,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MagiaModular":
        return cls(
            id=data.get("id", f"mag_{uuid.uuid4().hex[:8]}"),
            nome=data["nome"],
            principio=PrincipioKa(data.get("principio", PrincipioKa.CARMIM.value)),
            nem_requerido=int(data.get("nem_requerido", 5)),
            em_area=bool(data.get("em_area", False)),
            dados_dano=[TipoDado(v) for v in data.get("dados_dano", [])],
            modificadores=list(data.get("modificadores", [])),
            execucao=data.get("execucao", "Padrão"),
            alcance=data.get("alcance", "Toque"),
            alvo=data.get("alvo", "1 ser"),
            duracao=data.get("duracao", "Instantânea"),
            resistencia=data.get("resistencia", "Nenhuma"),
            descricao=data.get("descricao", ""),
            custo_ka_override=data.get("custo_ka_override"),
        )
