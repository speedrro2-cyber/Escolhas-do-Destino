"""Sistemas de Ofício (Alquimia, Colheita + Plantas de Ka, Forja e Mineração)."""
from typing import Dict, Any, Optional

from domain.enums.sistema_enums import NivelFerramenta, AtributoTipo
from domain.interfaces.contratos import IOficio, IRolador
from domain.models.dados import RoladorPadrao
from domain.models.personagem import Personagem


PLANTAS_DE_KA: Dict[str, str] = {
    "Daybloom": "Gera Ka enquanto tiver contato com luz solar.",
    "Nightshade": "Gera Ka enquanto tiver contato com luz lunar.",
    "Hydroangenas": "Gera Ka em contato com água.",
    "Thermalily": "Gera Ka em contato com fontes de calor extremo.",
    "Arcane Rose": "Gera Ka ao consumir conhecimento (apaga escritas ou memórias).",
    "Endoflame": "Gera Ka em contato com combustão.",
    "Entropinnyum": "Gera Ka ao absorver explosões.",
    "Gourmaryllis": "Gera Ka ao comer alimentos.",
    "Kekimurus": "Gera Ka ao comer especificamente bolos.",
    "Munchdew": "Gera Ka ao consumir folhas.",
    "Narslimmus": "Gera Ka ao destruir slimes.",
    "Walterilias": "Gera Ka ao consumir energia elétrica.",
    "Cinerias": "Gera Ka ao consumir corrupção e protege outras plantas.",
}

MOD_FERRAMENTA: Dict[NivelFerramenta, int] = {
    NivelFerramenta.SEM_FERRAMENTA: -3,
    NivelFerramenta.INICIAL: 0,
    NivelFerramenta.FERRO: 1,
    NivelFerramenta.PLATINA: 3,
    NivelFerramenta.TITANIO: 5,
}


class OficioAlquimia(IOficio):
    """Alquimia: 1d20 + (Medicina / Ciências / Ocultismo / Sobrevivência) > DT."""

    def __init__(self, rolador: Optional[IRolador] = None) -> None:
        self._rolador = rolador or RoladorPadrao()

    @property
    def nome(self) -> str:
        return "Alquimia"

    def executar(self, personagem: Personagem, pericia: str = "ciencias", dt: int = 12) -> Dict[str, Any]:
        permitidas = ("medicina", "ciencias", "ocultismo", "sobrevivencia")
        chave = pericia if pericia in permitidas else "ciencias"
        bonus = personagem.pericias.obter(chave).valor_total
        d20 = self._rolador.rolar_dado(20)
        total = d20 + bonus

        if total <= 10 or total <= dt:
            qualidade = "Falha ou Efeito Aleatório"
        elif total <= 15:
            qualidade = "Poção Básica"
        elif total <= 20:
            qualidade = "Poção Boa"
        elif total <= 23:
            qualidade = "Poção Ótima"
        else:
            qualidade = "Poção Lendária"

        return {
            "oficio": self.nome,
            "d20": d20,
            "bonus": bonus,
            "total": total,
            "dt": dt,
            "resultado": qualidade,
        }


class OficioColheita(IOficio):
    """Colheita: 1d20 + Perícia + Habilidade > DT; gasta metade do Ka (exceto Elfos/Apotecários)."""

    def __init__(self, rolador: Optional[IRolador] = None) -> None:
        self._rolador = rolador or RoladorPadrao()

    @property
    def nome(self) -> str:
        return "Colheita"

    def executar(
        self,
        personagem: Personagem,
        tipo_alvo: str = "pocao",
        bonus_habilidade: int = 0,
        dt: int = 10,
    ) -> Dict[str, Any]:
        fadigou = False
        if not personagem.isento_ka_colheita and personagem.status:
            fadigou = personagem.status.aplicar_custo_metade_ka_oficio()

        bonus_per = personagem.pericias.obter("sobrevivencia").valor_total
        d20 = self._rolador.rolar_dado(20)
        total = d20 + bonus_per + bonus_habilidade

        if tipo_alvo == "comestivel":
            if total <= 10 or total <= dt:
                achado = "Nada comestível"
            elif total <= 15:
                achado = "Planta Precária"
            elif total <= 20:
                achado = "Comida Básica"
            elif total <= 22:
                achado = "Comida Nutritiva"
            else:
                achado = "Banquete / Luxuoso"
        else:
            if total <= 10 or total <= dt:
                achado = "Mato"
            elif total <= 15:
                achado = "Erva Comum"
            elif total <= 19:
                achado = "Planta de Ka Básica ou Erva de Qualidade"
            elif total <= 22:
                achado = "Planta de Ka Intermediária"
            elif total <= 24:
                achado = "Planta de Ka Rara"
            else:
                achado = "Planta Pura de Ka"

        return {
            "oficio": self.nome,
            "tipo": tipo_alvo,
            "d20": d20,
            "total": total,
            "dt": dt,
            "resultado": achado,
            "fadiga_aplicada": fadigou,
            "ka_restante": personagem.status.ka.atual if personagem.status else 0,
        }


class OficioForja(IOficio):
    """Forja: 1d20 + (Sobrevivência / Profissão / Ocultismo / Ciências) > DT."""

    def __init__(self, rolador: Optional[IRolador] = None) -> None:
        self._rolador = rolador or RoladorPadrao()

    @property
    def nome(self) -> str:
        return "Forja"

    def executar(self, personagem: Personagem, pericia: str = "profissao", dt: int = 10) -> Dict[str, Any]:
        permitidas = ("sobrevivencia", "profissao", "ocultismo", "ciencias")
        chave = pericia if pericia in permitidas else "profissao"
        bonus = personagem.pericias.obter(chave).valor_total
        d20 = self._rolador.rolar_dado(20)
        total = d20 + bonus

        if total <= 5:
            qualidade = "Perde o Item"
        elif total <= 10 or total <= dt:
            qualidade = "Item Muito Frágil"
        elif total <= 15:
            qualidade = "Item Comum (sem bônus)"
        elif total <= 20:
            qualidade = "Item Raro (com bônus)"
        elif total <= 23:
            qualidade = "Item Épico (bônus alto)"
        else:
            qualidade = "Item Lendário (EXTRAI E POTENCIALIZA TODAS AS CARACTERÍSTICAS!)"

        return {
            "oficio": self.nome,
            "d20": d20,
            "bonus": bonus,
            "total": total,
            "dt": dt,
            "resultado": qualidade,
        }


class OficioMineracao(IOficio):
    """Mineração: 1d20 + FOR + Ferramenta >= DT; sucesso rola 1d100; gasta metade do Ka (exceto Anões/Mineiros)."""

    def __init__(self, rolador: Optional[IRolador] = None) -> None:
        self._rolador = rolador or RoladorPadrao()

    @property
    def nome(self) -> str:
        return "Mineração"

    def executar(
        self,
        personagem: Personagem,
        ferramenta: NivelFerramenta = NivelFerramenta.INICIAL,
        dt: int = 20,
    ) -> Dict[str, Any]:
        fadigou = False
        if not personagem.isento_ka_mineracao and personagem.status:
            fadigou = personagem.status.aplicar_custo_metade_ka_oficio()

        fadiga_atual = personagem.status.nivel_fadiga if personagem.status else 0
        forca = personagem.atributos.obter(AtributoTipo.FORCA, fadiga_atual)
        mod_ferr = MOD_FERRAMENTA[ferramenta]
        d20 = self._rolador.rolar_dado(20)
        total = d20 + forca + mod_ferr

        d100 = None
        if total >= dt:
            d100 = self._rolador.rolar_dado(100)
            if d100 <= 50:
                achado = "Comum (Pedra comum ou Sucata)"
            elif d100 <= 80:
                achado = "Incomum (Minério básico ou Pedra de Ka simples)"
            elif d100 <= 95:
                achado = "Raro (Minério raro ou Pedra de Ka intermediária)"
            else:
                achado = "LENDÁRIO (Minério LENDÁRIO e Pedra de Ka de alta qualidade)"
        else:
            achado = "Falha na extração (não atingiu a DT do local)."

        return {
            "oficio": self.nome,
            "d20": d20,
            "forca": forca,
            "mod_ferramenta": mod_ferr,
            "total": total,
            "dt": dt,
            "d100": d100,
            "resultado": achado,
            "fadiga_aplicada": fadigou,
            "ka_restante": personagem.status.ka.atual if personagem.status else 0,
        }
