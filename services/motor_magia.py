"""Serviços de Conjuração Modular e Corrupção Filosófica."""
from typing import Dict, Any, Optional
import random

from domain.enums.sistema_enums import EstadoRolagem, GrauCorrupcao, PrincipioKa
from domain.interfaces.contratos import IRolador
from domain.models.corrupcao import TABELA_MUTACOES
from domain.models.dados import RoladorPadrao
from domain.models.magia import MagiaModular
from domain.models.personagem import Personagem
from services.motor_rolagem import MotorResolucao


class MotorCorrupcao:
    """Resolve mutações filosóficas quando ocorre Falha Crítica (1 e 1) no uso do Ka."""

    def determinar_grau_por_custo(self, custo_ka: int) -> GrauCorrupcao:
        if custo_ka <= 3:
            return GrauCorrupcao.BAIXO
        if custo_ka <= 9:
            return GrauCorrupcao.MEDIO
        return GrauCorrupcao.ALTO

    def sortear_mutacao(self, principio: PrincipioKa, grau: GrauCorrupcao) -> str:
        opcoes = TABELA_MUTACOES.get(principio, {}).get(grau, [])
        if not opcoes:
            return f"Anomalia filosófica de {principio.value} ({grau.value})."
        return random.choice(opcoes)

    def aplicar_falha_critica(self, personagem: Personagem, magia: MagiaModular) -> str:
        grau = self.determinar_grau_por_custo(magia.custo_ka)
        mutacao = self.sortear_mutacao(magia.principio, grau)
        registro = f"[{magia.principio.value} | {grau.value}] {mutacao}"
        personagem.mutacoes.append(registro)
        return registro


class MotorMagia:
    """Executa a conjuração modular integrando Ocultismo, Ka, Regra de Ouro do Crítico e Corrupção."""

    def __init__(
        self,
        motor_rolagem: Optional[MotorResolucao] = None,
        motor_corrupcao: Optional[MotorCorrupcao] = None,
        rolador: Optional[IRolador] = None,
    ) -> None:
        self._rolador = rolador or RoladorPadrao()
        self._motor_rolagem = motor_rolagem or MotorResolucao(self._rolador)
        self._motor_corrupcao = motor_corrupcao or MotorCorrupcao()

    def conjurar(
        self,
        personagem: Personagem,
        magia: MagiaModular,
        dt_alvo: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Conjura uma magia modular aplicando:
        1. Validação de orçamento de PC.
        2. Desconto de Ka (com Prisão Mágica / Overcast / O Inexistente).
        3. Teste de Ocultismo (INT) com bônus de Foco Ocultista na Margem de Ameaça.
        4. Regra de Ouro: dados de dano NUNCA dobram; crítico ativa Impacto Máximo.
        5. Em Falha Crítica (1 e 1), dispara a Corrupção Filosófica.
        """
        valido, msg_orcamento = magia.validar_orcamento()
        if not valido:
            return {"sucesso": False, "mensagem": msg_orcamento}

        pagou, msg_ka = personagem.registrar_uso_ka(magia.custo_ka)
        if not pagou:
            return {"sucesso": False, "mensagem": msg_ka}

        rolagem = self._motor_rolagem.rolar_pericia_personagem(
            personagem,
            "ocultismo",
            margem_extra=magia.reducao_margem_ameaca,
            dt_alvo=dt_alvo,
        )

        # Falha Crítica -> Corrupção Filosófica
        if rolagem.estado == EstadoRolagem.FALHA_CRITICA:
            mutacao = self._motor_corrupcao.aplicar_falha_critica(personagem, magia)
            return {
                "sucesso": False,
                "estado": rolagem.estado.value,
                "rolagem": rolagem.to_dict(),
                "dano_total": 0,
                "mensagem": f"{msg_ka} FALHA CRÍTICA! Corrupção disparada: {mutacao}",
                "corrupcao": mutacao,
            }

        # Cálculo de Dano (Regra de Ouro: não dobra dados no crítico; crítico ativa Impacto Máximo)
        if rolagem.estado == EstadoRolagem.SUCESSO_CRITICO:
            dados_dano = [d.value for d in magia.dados_dano]
            efeito_critico = "IMPACTO MÁXIMO (dano teto automático)"
            if "critico_inevitavel" in magia.modificadores:
                efeito_critico += " + CONDIÇÃO INEVITÁVEL (sem resistência)"
        else:
            dados_dano = [self._rolador.rolar_dado(d.value) for d in magia.dados_dano]
            efeito_critico = None

        return {
            "sucesso": True,
            "estado": rolagem.estado.value,
            "rolagem": rolagem.to_dict(),
            "dano_total": sum(dados_dano),
            "dados_dano_rolados": dados_dano,
            "notacao_dano": magia.notacao_dano,
            "efeito_critico": efeito_critico,
            "mensagem": f"{msg_ka} Magia '{magia.nome}' conjurada!",
        }
