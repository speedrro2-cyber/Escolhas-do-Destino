"""Raiz de Agregado: Ficha de Personagem completa do sistema Johann."""
from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional

from domain.enums.sistema_enums import (
    SistemaRPG,
    RacaTipo,
    ClasseTipo,
    ArquetipoTipo,
    PrincipioKa,
)
from domain.interfaces.contratos import ISerializavel
from domain.models.atributos import Atributos, StatusVital
from domain.models.pericias import FichaPericias
from domain.models.equipamentos import Armadura
from domain.models.origens import CalculadoraOrigens, CATALOGO_RACAS
from domain.models.corrupcao import CATALOGO_GRAU_EXTREMO


@dataclass
class Personagem(ISerializavel):
    """Entidade central que reúne toda a ficha automática de um personagem."""
    nome: str
    sistema: SistemaRPG = SistemaRPG.ESCOLHAS_DO_DESTINO
    raca: RacaTipo = RacaTipo.HUMANO
    classe: ClasseTipo = ClasseTipo.GUERREIRO
    arquetipo: ArquetipoTipo = ArquetipoTipo.LINHA_DE_FRENTE
    trilha: str = ""
    nem: int = 5
    atributos: Atributos = field(default_factory=Atributos)
    status: Optional[StatusVital] = None
    pericias: FichaPericias = field(default_factory=FichaPericias)
    armadura: Armadura = field(default_factory=Armadura)
    defesa_outros: int = 0
    margem_ameaca_base: int = 0
    grau_extremo_ativo: Optional[PrincipioKa] = None
    mutacoes: List[str] = field(default_factory=list)
    condicoes: List[str] = field(default_factory=list)
    inventario: List[Dict[str, Any]] = field(default_factory=list)
    background: str = ""
    apagado_da_existencia: bool = False

    def __post_init__(self) -> None:
        if self.status is None:
            self.recalcular_status_vitais()

    @classmethod
    def criar_novo(
        cls,
        nome: str,
        raca: RacaTipo,
        classe: ClasseTipo,
        arquetipo: ArquetipoTipo,
        atributos_iniciais: Atributos,
        nem: int = 5,
        trilha: str = "",
    ) -> "Personagem":
        """Factory Method: aplica a pipeline completa (Raça -> Classe -> Vitais -> Perícias)."""
        atributos_ajustados, _ = CalculadoraOrigens.aplicar_modificadores_raciais(raca, atributos_iniciais)
        status = CalculadoraOrigens.calcular_status_vitais(classe, raca, atributos_ajustados, nem)
        pericias = CalculadoraOrigens.aplicar_pericias_iniciais(FichaPericias(), classe, raca)
        return cls(
            nome=nome,
            raca=raca,
            classe=classe,
            arquetipo=arquetipo,
            trilha=trilha,
            nem=nem,
            atributos=atributos_ajustados,
            status=status,
            pericias=pericias,
        )

    def recalcular_status_vitais(self) -> StatusVital:
        """Recalcula PV, Ka e Sanidade máximos (incluindo bônus de Acolchoamento e Grau Extremo)."""
        novo = CalculadoraOrigens.calcular_status_vitais(self.classe, self.raca, self.atributos, self.nem)
        novo.pv.maximo += self.armadura.bonus_pv_forja
        novo.pv.atual = novo.pv.maximo

        if self.grau_extremo_ativo == PrincipioKa.CARMIM:
            novo.sanidade.maximo = max(1, novo.sanidade.maximo // 2)
            novo.sanidade.atual = min(novo.sanidade.atual, novo.sanidade.maximo)

        self.status = novo
        return novo

    @property
    def defesa_passiva(self) -> int:
        """Fórmula Oficial: AGI (se não zerada pela Armadura Pesada) + Armadura + Forja + Outros + Grau Extremo."""
        debuff = self.armadura.obter_debuff(self.arquetipo)
        agi_efetiva = 0 if debuff.zera_agi_defesa else max(
            0,
            self.atributos.obter(
                __import__("domain.enums.sistema_enums", fromlist=["AtributoTipo"]).AtributoTipo.AGILIDADE,
                self.status.nivel_fadiga if self.status else 0,
            ) - debuff.penalidade_agi,
        )
        bonus_grau = 5 if self.grau_extremo_ativo == PrincipioKa.PROVIDENCIA else 0
        return (
            agi_efetiva
            + self.armadura.bonus_base_defesa
            + self.armadura.bonus_defesa_forja
            + self.defesa_outros
            + bonus_grau
        )

    def aceitar_grau_extremo(self, principio: PrincipioKa) -> str:
        """Aplica voluntariamente a Aceitação Total (Grau Extremo) na ficha."""
        self.grau_extremo_ativo = principio
        info = CATALOGO_GRAU_EXTREMO[principio]

        if principio == PrincipioKa.PROVIDENCIA:
            self.atributos.presenca = 1
        elif principio == PrincipioKa.CARMIM:
            self.atributos.forca += 2
            self.atributos.vigor += 2
            if self.status:
                self.status.sanidade.maximo = max(1, self.status.sanidade.maximo // 2)
                self.status.sanidade.atual = min(self.status.sanidade.atual, self.status.sanidade.maximo)

        self.mutacoes.append(f"[GRAU EXTREMO] {info.titulo}: {info.dadiva} | Preço: {info.preco}")
        return f"{self.nome} aceitou o Grau Extremo: {info.titulo} ({info.extremo_negativo})."

    def registrar_uso_ka(self, custo: int) -> tuple[bool, str]:
        """Gasta Ka considerando Prisão Mágica, Overcast e Corrupção do Vazio (O Inexistente)."""
        if self.status is None:
            return False, "Status vital não inicializado."
        debuff = self.armadura.obter_debuff(self.arquetipo)
        custo_total = custo + debuff.custo_extra_ka

        if self.status.ka.atual < custo_total:
            # Feiticeiro pode usar Overcast (pagar diferença com PV)
            if self.arquetipo == ArquetipoTipo.CONJURADOR_FEITICEIRO:
                falta = custo_total - self.status.ka.atual
                if self.status.pv.atual > falta:
                    self.status.ka.atual = 0
                    self.status.pv.gastar(falta)
                else:
                    return False, f"Ka ({self.status.ka.atual}) e PV insuficientes para Overcast (custo {custo_total})."
            else:
                return False, f"Ka insuficiente: necessário {custo_total}, atual {self.status.ka.atual}."
        else:
            self.status.ka.gastar(custo_total)

        aviso = f"Gasto de {custo_total} Ka realizado."
        if self.grau_extremo_ativo == PrincipioKa.VAZIO:
            novo_max = self.status.pv.reduzir_maximo(1)
            aviso += f" [O Inexistente] PV Máximo reduzido para {novo_max}."
            if novo_max <= 0:
                self.apagado_da_existencia = True
                aviso += " A FICHA FOI RASGADA: O personagem deixou de existir na história!"

        return True, aviso

    @property
    def isento_ka_colheita(self) -> bool:
        return CATALOGO_RACAS[self.raca].isento_ka_colheita or self.trilha.lower() in ("apotecário", "apotecario", "alquimista")

    @property
    def isento_ka_mineracao(self) -> bool:
        return CATALOGO_RACAS[self.raca].isento_ka_mineracao or self.trilha.lower() in ("mineiro", "ferreiro")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nome": self.nome,
            "sistema": self.sistema.value,
            "raca": self.raca.value,
            "classe": self.classe.value,
            "arquetipo": self.arquetipo.value,
            "trilha": self.trilha,
            "nem": self.nem,
            "atributos": self.atributos.to_dict(),
            "status": self.status.to_dict() if self.status else None,
            "pericias": self.pericias.to_dict(),
            "armadura": self.armadura.to_dict(),
            "defesa_outros": self.defesa_outros,
            "margem_ameaca_base": self.margem_ameaca_base,
            "grau_extremo_ativo": self.grau_extremo_ativo.value if self.grau_extremo_ativo else None,
            "mutacoes": list(self.mutacoes),
            "condicoes": list(self.condicoes),
            "inventario": list(self.inventario),
            "background": self.background,
            "apagado_da_existencia": self.apagado_da_existencia,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Personagem":
        grau_raw = data.get("grau_extremo_ativo")
        return cls(
            nome=data["nome"],
            sistema=SistemaRPG(data.get("sistema", SistemaRPG.ESCOLHAS_DO_DESTINO.value)),
            raca=RacaTipo(data.get("raca", RacaTipo.HUMANO.value)),
            classe=ClasseTipo(data.get("classe", ClasseTipo.GUERREIRO.value)),
            arquetipo=ArquetipoTipo(data.get("arquetipo", ArquetipoTipo.LINHA_DE_FRENTE.value)),
            trilha=data.get("trilha", ""),
            nem=int(data.get("nem", 5)),
            atributos=Atributos.from_dict(data.get("atributos", {})),
            status=StatusVital.from_dict(data["status"]) if data.get("status") else None,
            pericias=FichaPericias.from_dict(data.get("pericias", {})),
            armadura=Armadura.from_dict(data.get("armadura", {})),
            defesa_outros=int(data.get("defesa_outros", 0)),
            margem_ameaca_base=int(data.get("margem_ameaca_base", 0)),
            grau_extremo_ativo=PrincipioKa(grau_raw) if grau_raw else None,
            mutacoes=list(data.get("mutacoes", [])),
            condicoes=list(data.get("condicoes", [])),
            inventario=list(data.get("inventario", [])),
            background=data.get("background", ""),
            apagado_da_existencia=bool(data.get("apagado_da_existencia", False)),
        )
