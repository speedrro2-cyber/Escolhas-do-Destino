"""Motor de Resolução de Testes (Step System, Crítico por Margem e Corrupção 1&1)."""
from typing import Optional

from domain.enums.sistema_enums import AtributoTipo, EstadoRolagem, PrincipioKa
from domain.interfaces.contratos import IRolador
from domain.models.dados import ConjuntoDados, ResultadoRolagem, RoladorPadrao, TabelaDT
from domain.models.personagem import Personagem


class MotorResolucao:
    """Resolve testes puros de atributo e testes compostos (Atributo + Perícia)."""

    def __init__(self, rolador: Optional[IRolador] = None) -> None:
        self._rolador = rolador or RoladorPadrao()

    def rolar_apenas_atributo(self, nivel_atributo: int) -> tuple[int, list[int], str]:
        conjunto = ConjuntoDados.de_valor(nivel_atributo)
        total, dados = conjunto.rolar(self._rolador)
        return total, dados, conjunto.notacao()

    def resolver_teste(
        self,
        nivel_atributo: int,
        nivel_pericia: int,
        margem_ameaca: int = 0,
        dt_alvo: Optional[int] = None,
    ) -> ResultadoRolagem:
        """Executa o motor matemático exato migrado do Rust (main.rs / sistema.rs).

        Prioridade:
        1. Falha Crítica: res_atributo == 1 AND res_pericia == 1 (Corrupção).
        2. Sucesso Crítico: total_final >= max(0, max_total - margem_ameaca).
        3. Normal: caso contrário.
        """
        conj_attr = ConjuntoDados.de_valor(nivel_atributo)
        conj_per = ConjuntoDados.de_valor(nivel_pericia)

        res_attr, dados_attr = conj_attr.rolar(self._rolador)
        res_per, dados_per = conj_per.rolar(self._rolador)

        total_final = res_attr + res_per
        max_total = conj_attr.maximo() + conj_per.maximo()
        limiar_critico = max(0, max_total - max(0, margem_ameaca))

        if res_attr == 1 and res_per == 1:
            estado = EstadoRolagem.FALHA_CRITICA
        elif total_final >= limiar_critico:
            estado = EstadoRolagem.SUCESSO_CRITICO
        else:
            estado = EstadoRolagem.NORMAL

        return ResultadoRolagem(
            total_atributo=res_attr,
            total_pericia=res_per,
            total_final=total_final,
            maximo_possivel=max_total,
            margem_ameaca=margem_ameaca,
            estado=estado,
            notacao_atributo=conj_attr.notacao(),
            notacao_pericia=conj_per.notacao(),
            dados_atributo=dados_attr,
            dados_pericia=dados_per,
            dt_alvo=dt_alvo,
        )

    def rolar_pericia_personagem(
        self,
        personagem: Personagem,
        chave_pericia: str,
        margem_extra: int = 0,
        dt_alvo: Optional[int] = None,
    ) -> ResultadoRolagem:
        """Rola uma perícia diretamente da ficha, aplicando Fadiga e Grau Extremo do Nexus."""
        pericia = personagem.pericias.obter(chave_pericia)
        attr_tipo = pericia.atributo_base
        fadiga = personagem.status.nivel_fadiga if personagem.status else 0

        # Regra do Arauto do Paradoxo (Nexus Grau Extremo): INT substitui FOR/AGI
        if personagem.grau_extremo_ativo == PrincipioKa.NEXUS and attr_tipo in (
            AtributoTipo.FORCA,
            AtributoTipo.AGILIDADE,
        ):
            attr_tipo = AtributoTipo.INTELECTO

        nivel_attr = personagem.atributos.obter(attr_tipo, fadiga)
        nivel_per = pericia.valor_total
        margem_total = personagem.margem_ameaca_base + margem_extra
        return self.resolver_teste(nivel_attr, nivel_per, margem_total, dt_alvo)

    @staticmethod
    def calcular_dts_estatisticas(nivel_atributo: int, nivel_pericia: int) -> TabelaDT:
        return TabelaDT.calcular(nivel_atributo, nivel_pericia)
