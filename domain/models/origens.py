"""Definições de Raças, Classes Clássicas e Arquétipos Modulares."""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from domain.enums.sistema_enums import RacaTipo, ClasseTipo, ArquetipoTipo
from domain.models.atributos import Atributos, Recurso, StatusVital
from domain.models.pericias import FichaPericias


@dataclass(frozen=True)
class DadosRaca:
    tipo: RacaTipo
    mod_atributos: Dict[str, int] = field(default_factory=dict)
    bonus_presenca_ka: int = 0
    pericias_inatas: Tuple[str, ...] = field(default_factory=tuple)
    vantagens: str = ""
    desvantagens: str = ""
    isento_ka_colheita: bool = False
    isento_ka_mineracao: bool = False


@dataclass(frozen=True)
class DadosClasse:
    tipo: ClasseTipo
    pv_base: int
    pv_por_nem: int
    ka_base: int
    ka_por_nem: int
    san_base: int
    san_por_nem: int
    pericias_pontos_base: int
    usa_presenca_pericias: bool
    pericias_treinadas: Tuple[str, ...]
    trilhas: Tuple[str, ...]


CATALOGO_RACAS: Dict[RacaTipo, DadosRaca] = {
    RacaTipo.ALIENIGENA: DadosRaca(RacaTipo.ALIENIGENA, {}, 0, ("ciencias", "pilotagem"), "Anatomia Desconhecida (crítico recebido /2)", "-1 dado Fortitude fora do planeta natal"),
    RacaTipo.ANAO: DadosRaca(RacaTipo.ANAO, {}, 0, ("fortitude", "profissao"), "Resistência ao Calor; isento de Ka na Mineração", "-1 dado Atletismo e Intimidação", isento_ka_mineracao=True),
    RacaTipo.ARCANJO: DadosRaca(RacaTipo.ARCANJO, {}, 0, ("religiao", "percepcao"), "Voo natural (12m)", "Nenhuma desvantagem natural"),
    RacaTipo.DEVORADOR: DadosRaca(RacaTipo.DEVORADOR, {}, 0, ("luta", "intimidacao"), "Predador Perfeito; ataques com Antika; +1 atributo", "-1 Diplomacia; fome insaciável"),
    RacaTipo.DIVINO: DadosRaca(RacaTipo.DIVINO, {}, 1, ("ocultismo", "diplomacia"), "Presença do Além; Tanque Reserva (+1 PRE no Ka)", "Vínculo dependente de adoração"),
    RacaTipo.DRUIDA: DadosRaca(RacaTipo.DRUIDA, {}, 0, ("sobrevivencia", "adestramento"), "Zooglota; Mestre da Floresta", "Dobro de dano de combustão"),
    RacaTipo.ELFO: DadosRaca(RacaTipo.ELFO, {"vigor": -1}, 0, ("ocultismo", "percepcao"), "Visão Noturna; Afinidade Mágica; isento de Ka na Colheita", "Inicia com VIG reduzido; dobro dano metais", isento_ka_colheita=True),
    RacaTipo.GOBLIN: DadosRaca(RacaTipo.GOBLIN, {"agilidade": 1, "vigor": -1}, 0, ("crime", "reflexos"), "Ágil (+1 AGI); Saquear (+1 Crime)", "-1 VIG; penalidade social"),
    RacaTipo.HUMANO: DadosRaca(RacaTipo.HUMANO, {}, 0, (), "Livre Arbítrio; 1 grau de versatilidade", "Fragilidade humana"),
    RacaTipo.HIBRIDO: DadosRaca(RacaTipo.HIBRIDO, {}, 0, (), "1 passiva e 1 perícia das raças matrizes", "Herda desvantagens das matrizes"),
    RacaTipo.KURO_KAN: DadosRaca(RacaTipo.KURO_KAN, {"agilidade": 1, "forca": -1}, 0, ("ocultismo", "percepcao"), "Telepatia, telecinese e teletransporte; vínculo com Lesmas", "Menor força física"),
    RacaTipo.REPTILIANO: DadosRaca(RacaTipo.REPTILIANO, {}, 0, ("furtividade", "reflexos"), "Metamorfose (+1/+3 Furtividade)", "-1 Diplomacia na forma base"),
    RacaTipo.ROBO: DadosRaca(RacaTipo.ROBO, {}, 0, ("tecnologia", "tatica"), "Lógica Fria; Corpo Modular (+1 Fortitude)", "Dependência energética"),
    RacaTipo.SHURIANO: DadosRaca(RacaTipo.SHURIANO, {"presenca": -1}, 0, ("ocultismo", "religiao"), "Nascido da Magia (+1 espaço); Poder Oculto Animal", "-1 Presença"),
    RacaTipo.TITA: DadosRaca(RacaTipo.TITA, {"forca": 1, "agilidade": -1}, 0, ("atletismo", "fortitude"), "Força de Mil Homens (armas pesadas em 1 mão)", "-1 Agilidade"),
    RacaTipo.TRITAO_SEREIA: DadosRaca(RacaTipo.TRITAO_SEREIA, {}, 0, ("sobrevivencia", "atletismo"), "Nado Livre; Armadura de Escamas (+1 Defesa)", "-1 AGI fora d'água"),
    RacaTipo.VAMPIRO: DadosRaca(RacaTipo.VAMPIRO, {}, 0, ("fortitude", "percepcao"), "Regeneração por sangue; Visão Noturna", "Queima ao sol; prata anula regeneração"),
    RacaTipo.VITAFLORA: DadosRaca(RacaTipo.VITAFLORA, {"intelecto": -1}, 0, ("sobrevivencia", "ciencias"), "Fotossíntese; Raízes Ancestrais (6m)", "Dobro dano fogo/frio; -1 INT"),
    RacaTipo.ZOOARKIANO: DadosRaca(RacaTipo.ZOOARKIANO, {}, 0, ("sobrevivencia",), "Passivas conforme o animal base", "Desvantagens do animal base"),
}


CATALOGO_CLASSES: Dict[ClasseTipo, DadosClasse] = {
    ClasseTipo.ARTIFICE: DadosClasse(ClasseTipo.ARTIFICE, 14, 3, 3, 3, 18, 4, 7, False, ("tecnologia",), ("Alquimista", "Artilheiro", "Escudeiro", "Ferreiro")),
    ClasseTipo.BARBARO: DadosClasse(ClasseTipo.BARBARO, 17, 5, 2, 2, 12, 3, 1, False, ("luta",), ("Guerreiro Ancestral", "Berserk", "Bom de Guerra")),
    ClasseTipo.BARDO: DadosClasse(ClasseTipo.BARDO, 10, 2, 4, 3, 10, 2, 6, False, ("artes",), ("Maestro Arcano", "Charlie Mike", "Virtuoso das Máscaras", "Velvet Step", "Echo Bard")),
    ClasseTipo.BRUXO: DadosClasse(ClasseTipo.BRUXO, 12, 3, 8, 6, 12, 3, 4, False, ("ocultismo",), ("Espírito da Natureza", "Cultista", "Possuído")),
    ClasseTipo.CLERIGO: DadosClasse(ClasseTipo.CLERIGO, 10, 3, 6, 4, 20, 4, 4, True, ("religiao",), ("Profeta", "Curandeiro", "Teólogo")),
    ClasseTipo.FEITICEIRO: DadosClasse(ClasseTipo.FEITICEIRO, 13, 4, 7, 5, 14, 4, 5, False, ("ocultismo", "vontade"), ("Alma do Relógio", "Linhagem", "Iluminado", "Desencantado", "Feiticeiro Rúnico", "Feiticeiro Puro")),
    ClasseTipo.GUARDIAO: DadosClasse(ClasseTipo.GUARDIAO, 15, 3, 5, 3, 20, 5, 4, False, ("sobrevivencia",), ("Aliado da Plantera", "Caçador", "Guardião das Bestas", "Predestinado")),
    ClasseTipo.GUERREIRO: DadosClasse(ClasseTipo.GUERREIRO, 16, 5, 3, 3, 12, 3, 1, False, ("luta",), ("Atirador", "Cavalheiro", "Cavaleiro Arcano", "Combeiro", "Graduado", "Purple Dragon Knight", "Samurai")),
    ClasseTipo.LADINO: DadosClasse(ClasseTipo.LADINO, 14, 2, 4, 3, 15, 4, 3, False, ("furtividade", "reflexos"), ("Assassino", "Coach", "Esgrimista", "Explorador", "Investigador", "Ladrão", "Trapaceiro Arcano")),
    ClasseTipo.MONGE: DadosClasse(ClasseTipo.MONGE, 12, 2, 6, 1, 18, 6, 5, False, ("vontade",), ("Dobrador", "Louco e Sonhador", "Ninja", "Messias", "Mestre de Combate", "Sensei")),
    ClasseTipo.PALADINO: DadosClasse(ClasseTipo.PALADINO, 20, 6, 3, 2, 15, 3, 2, False, ("religiao", "fortitude"), ("Arcanjo", "Amigo da Vizinhança", "Deus Devorado", "Maquiavélico")),
}


class CalculadoraOrigens:
    """Serviço de domínio responsável por aplicar modificadores de Raça, Classe e NEM."""

    @staticmethod
    def aplicar_modificadores_raciais(raca: RacaTipo, atributos_base: Atributos) -> Tuple[Atributos, int]:
        dados = CATALOGO_RACAS[raca]
        novo = Atributos.from_dict(atributos_base.to_dict())
        for campo, delta in dados.mod_atributos.items():
            setattr(novo, campo, max(0, getattr(novo, campo) + delta))
        return novo, dados.bonus_presenca_ka

    @staticmethod
    def calcular_status_vitais(
        classe: ClasseTipo,
        raca: RacaTipo,
        atributos: Atributos,
        nem: int = 0,
    ) -> StatusVital:
        """Fórmulas oficiais:
        PV = (PV_base + VIG) + ((PV_nem + VIG) * passos_nem)
        KA = (KA_base + PRE_ka) + ((KA_nem + PRE_ka) * passos_nem)
        SAN = SAN_base + (SAN_nem * passos_nem)
        """
        c = CATALOGO_CLASSES[classe]
        dados_raca = CATALOGO_RACAS[raca]
        passos = max(0, nem // 5)
        vig = atributos.vigor
        pre_ka = atributos.presenca + dados_raca.bonus_presenca_ka

        pv_total = (c.pv_base + vig) + ((c.pv_por_nem + vig) * passos)
        ka_total = (c.ka_base + pre_ka) + ((c.ka_por_nem + pre_ka) * passos)
        san_total = c.san_base + (c.san_por_nem * passos)

        return StatusVital(
            pv=Recurso(atual=pv_total, maximo=pv_total),
            ka=Recurso(atual=ka_total, maximo=ka_total),
            sanidade=Recurso(atual=san_total, maximo=san_total),
        )

    @staticmethod
    def calcular_pontos_pericia(classe: ClasseTipo, atributos: Atributos) -> int:
        c = CATALOGO_CLASSES[classe]
        mod = atributos.presenca if c.usa_presenca_pericias else atributos.intelecto
        return max(1, c.pericias_pontos_base + mod)

    @staticmethod
    def aplicar_pericias_iniciais(ficha: FichaPericias, classe: ClasseTipo, raca: RacaTipo) -> FichaPericias:
        for chave in CATALOGO_RACAS[raca].pericias_inatas:
            if chave in ficha.itens:
                ficha.itens[chave].bonus_inato += 1
        for chave in CATALOGO_CLASSES[classe].pericias_treinadas:
            if chave in ficha.itens:
                ficha.itens[chave].pontos_gastos += 1
        return ficha
