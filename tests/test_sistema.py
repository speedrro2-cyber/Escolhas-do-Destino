"""Suite de testes unitários validando todas as regras do sistema Johann."""
import unittest
from typing import List

from domain.enums.sistema_enums import (
    RacaTipo,
    ClasseTipo,
    ArquetipoTipo,
    TierArmadura,
    PrincipioKa,
    TipoDado,
    EstadoRolagem,
    NivelFerramenta,
)
from domain.interfaces.contratos import IRolador
from domain.models.atributos import Atributos
from domain.models.dados import ConjuntoDados, TabelaDT
from domain.models.magia import MagiaModular
from domain.models.personagem import Personagem
from infrastructure.database import DatabaseManager
from infrastructure.repositories.sqlite_personagem_repo import SQLitePersonagemRepository
from infrastructure.repositories.sqlite_magia_repo import SQLiteMagiaRepository
from services.motor_magia import MotorMagia
from services.motor_oficios import OficioAlquimia, OficioColheita, OficioForja, OficioMineracao
from services.motor_rolagem import MotorResolucao


class RoladorMock(IRolador):
    """Permite simular valores determinísticos de dados em testes."""
    def __init__(self, valores: List[int]) -> None:
        self._valores = list(valores)

    def rolar_dado(self, faces: int) -> int:
        return self._valores.pop(0)


class TestSistemaJohann(unittest.TestCase):
    def test_step_system_conversao(self) -> None:
        self.assertEqual(ConjuntoDados.de_valor(0).notacao(), "1d4")
        self.assertEqual(ConjuntoDados.de_valor(4).notacao(), "1d12")
        self.assertEqual(ConjuntoDados.de_valor(5).notacao(), "1d20")
        self.assertEqual(ConjuntoDados.de_valor(6).notacao(), "1d20 + 1d4")
        self.assertEqual(ConjuntoDados.de_valor(11).notacao(), "2d20")

    def test_critico_e_falha_critica(self) -> None:
        # 1 e 1 -> Falha Crítica (Corrupção)
        motor_falha = MotorResolucao(RoladorMock([1, 1]))
        res = motor_falha.resolver_teste(4, 4, margem_ameaca=1)
        self.assertEqual(res.estado, EstadoRolagem.FALHA_CRITICA)

        # 12 + 11 = 23 em 1d12+1d12 (máx 24) com margem 1 -> Sucesso Crítico
        motor_crit = MotorResolucao(RoladorMock([12, 11]))
        res2 = motor_crit.resolver_teste(4, 4, margem_ameaca=1)
        self.assertEqual(res2.estado, EstadoRolagem.SUCESSO_CRITICO)

    def test_dts_estatisticas(self) -> None:
        dts = TabelaDT.calcular(5, 5)  # 1d20 + 1d20 -> média 21, DP ~8.16
        self.assertEqual(dts.normal, 21)
        self.assertEqual(dts.facil, 13)
        self.assertEqual(dts.dificil, 29)

    def test_armadura_pontos_forja_e_defesa(self) -> None:
        p = Personagem.criar_novo(
            "Kael", RacaTipo.HUMANO, ClasseTipo.GUERREIRO, ArquetipoTipo.LINHA_DE_FRENTE,
            Atributos(forca=3, agilidade=3, intelecto=1, vigor=3, presenca=1), nem=10
        )
        p.armadura.tier = TierArmadura.PESADA  # +9 base, 10 PF, zera AGI na defesa!
        ok, _ = p.armadura.adicionar_melhoria("defesa_passiva")
        self.assertTrue(ok)
        self.assertEqual(p.defesa_passiva, 10)  # 0 (AGI zerada) + 9 + 1

    def test_engenharia_arcana_e_grau_extremo(self) -> None:
        p = Personagem.criar_novo(
            "Nox", RacaTipo.ELFO, ClasseTipo.FEITICEIRO, ArquetipoTipo.CONJURADOR_FEITICEIRO,
            Atributos(forca=1, agilidade=2, intelecto=4, vigor=2, presenca=3), nem=35
        )
        # Lança de Fogo Negro (23 PC): 2d8 (12) + Foco (4) + Perfuração (4) + Condição Menor (3)
        magia = MagiaModular(
            nome="Lança de Fogo Negro",
            principio=PrincipioKa.CARMIM,
            nem_requerido=35,
            dados_dano=[TipoDado.D8, TipoDado.D8],
            modificadores=["foco_ocultista", "perfuracao_arcana", "condicao_menor"],
        )
        valido, _ = magia.validar_orcamento()
        self.assertTrue(valido)
        self.assertEqual(magia.pontos_criacao_gastos, 23)

        # Força Falha Crítica (1 e 1) -> dispara Corrupção
        motor_mag = MotorMagia(motor_rolagem=MotorResolucao(RoladorMock([1, 1])))
        res = motor_mag.conjurar(p, magia)
        self.assertEqual(res["estado"], EstadoRolagem.FALHA_CRITICA.value)
        self.assertTrue(len(p.mutacoes) >= 1)

        # Grau Extremo Vazio (O Inexistente)
        p.aceitar_grau_extremo(PrincipioKa.VAZIO)
        pv_antes = p.status.pv.maximo
        p.registrar_uso_ka(1)
        self.assertEqual(p.status.pv.maximo, pv_antes - 1)

    def test_oficios_e_persistencia_sqlite(self) -> None:
        db = DatabaseManager(":memory:")
        repo_p = SQLitePersonagemRepository(db)
        repo_m = SQLiteMagiaRepository(db)

        p = Personagem.criar_novo(
            "Thorin", RacaTipo.ANAO, ClasseTipo.ARTIFICE, ArquetipoTipo.SUPORTE,
            Atributos(forca=3, agilidade=1, intelecto=4, vigor=3, presenca=2), nem=15
        )
        ka_antes = p.status.ka.atual
        res_min = OficioMineracao(RoladorMock([18, 98])).executar(p, NivelFerramenta.TITANIO, dt=20)
        self.assertIn("LENDÁRIO", res_min["resultado"])
        self.assertEqual(p.status.ka.atual, ka_antes)  # Anão isento do custo de Ka!

        res_alq = OficioAlquimia(RoladorMock([20])).executar(p, dt=12)
        self.assertIn("Poção", res_alq["resultado"])

        repo_p.salvar(p)
        carregado = repo_p.carregar("Thorin")
        self.assertIsNotNone(carregado)
        self.assertEqual(carregado.nome, "Thorin")

        m = MagiaModular(nome="Chama Inicial", principio=PrincipioKa.NEXUS, nem_requerido=5, dados_dano=[TipoDado.D4])
        repo_m.salvar("Thorin", m)
        self.assertEqual(len(repo_m.listar_por_personagem("Thorin")), 1)
        db.fechar()


if __name__ == "__main__":
    unittest.main()
