"""Enumerações fundamentais do sistema Escolhas do Destino / Sussurros da Calamidade."""
from enum import Enum


class SistemaRPG(str, Enum):
    ESCOLHAS_DO_DESTINO = "Escolhas do Destino"
    SUSSURROS_DA_CALAMIDADE = "Sussurros da Calamidade"


class TipoDado(int, Enum):
    D4 = 4
    D6 = 6
    D8 = 8
    D10 = 10
    D12 = 12
    D20 = 20

    @property
    def notacao(self) -> str:
        return f"1d{self.value}"


class EstadoRolagem(str, Enum):
    NORMAL = "Normal"
    SUCESSO_CRITICO = "SucessoCritico"
    FALHA_CRITICA = "FalhaCritica"


class AtributoTipo(str, Enum):
    FORCA = "forca"
    AGILIDADE = "agilidade"
    INTELECTO = "intelecto"
    VIGOR = "vigor"
    PRESENCA = "presenca"


class RacaTipo(str, Enum):
    ALIENIGENA = "Alienígena"
    ANAO = "Anão"
    ARCANJO = "Arcanjo"
    DEVORADOR = "Devorador"
    DIVINO = "Divino"
    DRUIDA = "Druida"
    ELFO = "Elfo"
    GOBLIN = "Goblin"
    HUMANO = "Humano"
    HIBRIDO = "Híbrido"
    KURO_KAN = "Kuro Kan"
    REPTILIANO = "Reptiliano"
    ROBO = "Robô"
    SHURIANO = "Shuriano"
    TITA = "Titã"
    TRITAO_SEREIA = "Tritão/Sereia"
    VAMPIRO = "Vampiro"
    VITAFLORA = "Vitaflora"
    ZOOARKIANO = "Zooarkiano"


class ClasseTipo(str, Enum):
    ARTIFICE = "Artífice"
    BARBARO = "Bárbaro"
    BARDO = "Bardo"
    BRUXO = "Bruxo"
    CLERIGO = "Clérigo"
    FEITICEIRO = "Feiticeiro"
    GUARDIAO = "Guardião"
    GUERREIRO = "Guerreiro"
    LADINO = "Ladino"
    MONGE = "Monge"
    PALADINO = "Paladino"


class ArquetipoTipo(str, Enum):
    LINHA_DE_FRENTE = "Linha de Frente (Melee)"
    ATIRADOR = "Atirador (Ranged)"
    CONJURADOR_MAGO = "Conjurador - Mago (INT)"
    CONJURADOR_FEITICEIRO = "Conjurador - Feiticeiro (VIG)"
    CONJURADOR_BRUXO = "Conjurador - Bruxo (PRE)"
    SUPORTE = "Suporte"


class TierArmadura(str, Enum):
    NENHUMA = "Sem Armadura"
    LEVE = "Leve (Tier 1)"
    MEDIA = "Média (Tier 2)"
    PESADA = "Pesada (Tier 3)"


class PrincipioKa(str, Enum):
    NEXUS = "Nexus"
    PROVIDENCIA = "Providência"
    CARMIM = "Carmim"
    VAZIO = "Vazio"


class CatarseTipo(str, Enum):
    ABISMO = "Abismo"
    DEVOCAO = "Devoção"
    ECO = "Eco"
    PURIFICACAO = "Purificação"
    INTRUSAO = "Intrusão"
    CONTROLE = "Controle"


class GrauCorrupcao(str, Enum):
    BAIXO = "Grau Baixo (Instantâneo/Cena)"
    MEDIO = "Grau Médio (Até o Descanso)"
    ALTO = "Grau Alto (Permanente Menor)"
    EXTREMO = "Grau Extremo (Aceitação Total)"


class NivelFerramenta(str, Enum):
    SEM_FERRAMENTA = "Sem Ferramenta (-3)"
    INICIAL = "Inicial (0)"
    FERRO = "Ferro (+1)"
    PLATINA = "Platina (+3)"
    TITANIO = "Titânio (+5)"
