"""Modelos de Corrupção Filosófica, Catarses e Graus Extremos (Aceitação Total)."""
from dataclasses import dataclass
from typing import Dict, List

from domain.enums.sistema_enums import PrincipioKa, GrauCorrupcao, CatarseTipo


@dataclass(frozen=True)
class GrauExtremoInfo:
    principio: PrincipioKa
    titulo: str
    extremo_negativo: str
    dadiva: str
    preco: str


CATALOGO_GRAU_EXTREMO: Dict[PrincipioKa, GrauExtremoInfo] = {
    PrincipioKa.NEXUS: GrauExtremoInfo(
        principio=PrincipioKa.NEXUS,
        titulo="O Arauto do Paradoxo",
        extremo_negativo="Paradoxo",
        dadiva="Usa Intelecto (INT) no lugar de FOR ou AGI para qualquer teste físico ou de combate.",
        preco="Sofre 1d6 de Dano Verdadeiro por rodada em toda cena de combate (a realidade tenta apagá-lo).",
    ),
    PrincipioKa.PROVIDENCIA: GrauExtremoInfo(
        principio=PrincipioKa.PROVIDENCIA,
        titulo="O Juiz Imutável",
        extremo_negativo="Dogma",
        dadiva="Imunidade permanente a alterações de status, medo e controle mental; +5 na Defesa base.",
        preco="Perde o livre-arbítrio sob leis absolutas do Mestre; atributo Presença travado em 1.",
    ),
    PrincipioKa.CARMIM: GrauExtremoInfo(
        principio=PrincipioKa.CARMIM,
        titulo="A Carne Saciada",
        extremo_negativo="Obsessão",
        dadiva="+2 permanente em FOR e VIG; ataques corporais ignoram resistências e curam 1d6 PV ao causar dano letal.",
        preco="Sanidade máxima cortada pela metade; tratado como Criatura (Monstro), vulnerável a banimento.",
    ),
    PrincipioKa.VAZIO: GrauExtremoInfo(
        principio=PrincipioKa.VAZIO,
        titulo="O Inexistente",
        extremo_negativo="Anulação",
        dadiva="Semi-intangível permanente: 50% de chance de ignorar qualquer ataque físico ou mágico.",
        preco="Cada uso de Ka reduz o PV Máximo em 1. Ao chegar a 0, o personagem é apagado da existência.",
    ),
}


TABELA_MUTACOES: Dict[PrincipioKa, Dict[GrauCorrupcao, List[str]]] = {
    PrincipioKa.NEXUS: {
        GrauCorrupcao.BAIXO: [
            "Gravidade Caótica: A gravidade falha por 1 rodada; deslocamento reduzido à metade.",
            "Fragilidade Momentânea: As ligações moleculares vibram; -2 Defesa até o próximo turno.",
        ],
        GrauCorrupcao.MEDIO: [
            "Petrificação Parcial: Parte do corpo se mistura ao ambiente inorgânico até o descanso.",
            "Condutividade Extrema: O corpo atrai energia dispersa; vulnerabilidade elétrica até o descanso.",
        ],
        GrauCorrupcao.ALTO: [
            "Anomalia Magnética: Objetos metálicos pequenos orbitam o personagem; Furtividade impossível.",
            "Eco Gravitacional: Golpes físicos contra você empurram 3 metros para trás permanentemente.",
        ],
    },
    PrincipioKa.PROVIDENCIA: {
        GrauCorrupcao.BAIXO: [
            "Mordaça da Ordem: Cordas vocais seladas contra heresias; sem fala por 1 rodada.",
            "Falso Julgamento: Paranoia autoritária; -1 em testes de Vontade na cena.",
        ],
        GrauCorrupcao.MEDIO: [
            "Juramento Forçado: O conjurador fica preso à verdade literal até o próximo descanso.",
            "Peso da Coroa: Todo gasto de Ka aumenta em +1 até o descanso.",
        ],
        GrauCorrupcao.ALTO: [
            "Marca do Herege: Selo profano na pele; falha automática em Diplomacia religiosa.",
            "Olhar do Juiz: Rigidez dogmática permanente; -1 em Presença.",
        ],
    },
    PrincipioKa.CARMIM: {
        GrauCorrupcao.BAIXO: [
            "Hemorragia Emocional: Feridas abrem-se expelindo fúria; sangramento por 2 rodadas.",
            "Dor Fantasma: Os nervos falham; desvantagem no próximo teste físico.",
        ],
        GrauCorrupcao.MEDIO: [
            "Sobrecarga Neural: Emoções extremas; desvantagem em Vontade e Percepção até o descanso.",
            "Olho Extra Temporário: Mutação ocular pulsando no pescoço até o descanso.",
        ],
        GrauCorrupcao.ALTO: [
            "Cicatriz Pulsante: Hipertrofia grotesca permanente; penalidade social.",
            "Vínculo de Vitalidade: Fome instintiva constante por sangue ou carne.",
        ],
    },
    PrincipioKa.VAZIO: {
        GrauCorrupcao.BAIXO: [
            "Lapso Temporal: Arrastado 1 segundo no passado; perde a reação ou -2 na Iniciativa.",
            "Esquecimento Fugaz: Esquece momentaneamente a magia conjurada por 1 rodada.",
        ],
        GrauCorrupcao.MEDIO: [
            "Dessincronização: Ataques corpo a corpo contra você têm vantagem até o descanso.",
            "Envelhecimento Efêmero: -1 em Força temporariamente até o descanso.",
        ],
        GrauCorrupcao.ALTO: [
            "Sombra Autônoma: Sua sombra se descola dos pés e age com atraso inquietante.",
            "Apagamento Parcial: Uma memória de infância é deletada para sempre da realidade.",
        ],
    },
}


DESCRICOES_CATARSES: Dict[CatarseTipo, str] = {
    CatarseTipo.ABISMO: "O conhecimento encontrado quando não há mais nada para conhecer (Conhecimentos Perdidos).",
    CatarseTipo.DEVOCAO: "Dedicar a própria existência a algo maior que si (Mecânicas de Sacrifício).",
    CatarseTipo.ECO: "A dor fantasma de algo apagado da história (Multiversos e Linhas Temporais).",
    CatarseTipo.PURIFICACAO: "O ato cirúrgico de silenciar o excesso (Expurgo da Alma).",
    CatarseTipo.INTRUSAO: "Abrir o universo com as próprias mãos para senti-lo sangrar (Armas Vivas e Parasitas).",
    CatarseTipo.CONTROLE: "Imposição monumental que amarra a matéria a constantes e acordos inquebráveis.",
}
