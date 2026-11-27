"""Aplicação Desktop Johann (Tkinter POO) - Substitui Tauri + HTML/JS com 0 dependências externas."""
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, List

from domain.enums.sistema_enums import (
    AtributoTipo,
    RacaTipo,
    ClasseTipo,
    ArquetipoTipo,
    TierArmadura,
    PrincipioKa,
    TipoDado,
    EstadoRolagem,
    NivelFerramenta,
)
from domain.interfaces.contratos import IRepositorioPersonagem, IRepositorioMagia
from domain.models.atributos import Atributos
from domain.models.equipamentos import CATALOGO_MELHORIAS_FORJA
from domain.models.magia import MagiaModular, MODIFICADORES_MAGIA, obter_orcamento_por_nem
from domain.models.pericias import CATALOGO_PERICIAS
from domain.models.personagem import Personagem
from services.motor_magia import MotorMagia
from services.motor_oficios import (
    OficioAlquimia,
    OficioColheita,
    OficioForja,
    OficioMineracao,
    PLANTAS_DE_KA,
)
from services.motor_rolagem import MotorResolucao
from ui import tema


class AplicacaoJohann(tk.Tk):
    """Janela Principal do Sistema de Fichas Automáticas Johann (Escolhas do Destino)."""

    def __init__(
        self,
        repo_personagem: IRepositorioPersonagem,
        repo_magia: IRepositorioMagia,
        motor_rolagem: MotorResolucao,
        motor_magia: MotorMagia,
    ) -> None:
        super().__init__()
        self.repo_personagem = repo_personagem
        self.repo_magia = repo_magia
        self.motor_rolagem = motor_rolagem
        self.motor_magia = motor_magia

        self.oficio_alquimia = OficioAlquimia()
        self.oficio_colheita = OficioColheita()
        self.oficio_forja = OficioForja()
        self.oficio_mineracao = OficioMineracao()

        self.personagem = Personagem.criar_novo(
            nome="Johann",
            raca=RacaTipo.HUMANO,
            classe=ClasseTipo.FEITICEIRO,
            arquetipo=ArquetipoTipo.CONJURADOR_FEITICEIRO,
            atributos_iniciais=Atributos(forca=1, agilidade=2, intelecto=3, vigor=2, presenca=2),
            nem=15,
        )
        self.magias: List[MagiaModular] = []

        self._configurar_janela()
        self._construir_interface()
        self._sincronizar_tela_com_personagem()

    def _configurar_janela(self) -> None:
        self.title("JOHANN — Sistema de Fichas Automáticas | Escolhas do Destino")
        self.geometry("1220x780")
        self.configure(bg=tema.COR_FUNDO)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=tema.COR_FUNDO, borderwidth=0)
        style.configure("TNotebook.Tab", background=tema.COR_BLOCO, foreground=tema.COR_TEXTO, padding=[14, 6])
        style.map("TNotebook.Tab", background=[("selected", tema.COR_CARMIM)])

    def _construir_interface(self) -> None:
        self._construir_cabecalho()
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        self.aba_ficha = tk.Frame(self.notebook, bg=tema.COR_FUNDO)
        self.aba_magia = tk.Frame(self.notebook, bg=tema.COR_FUNDO)
        self.aba_oficios = tk.Frame(self.notebook, bg=tema.COR_FUNDO)

        self.notebook.add(self.aba_ficha, text="Ficha & Combate")
        self.notebook.add(self.aba_magia, text="Engenharia Arcana & Corrupção")
        self.notebook.add(self.aba_oficios, text="Ofícios & Plantas de Ka")

        self._construir_aba_ficha()
        self._construir_aba_magia()
        self._construir_aba_oficios()

    # ------------------------------------------------------------------
    # CABEÇALHO (Nome, Origens, NEM, Salvar/Carregar)
    # ------------------------------------------------------------------
    def _construir_cabecalho(self) -> None:
        bar = tk.Frame(self, bg=tema.COR_BLOCO, padx=12, pady=10, highlightbackground=tema.COR_BORDA, highlightthickness=1)
        bar.pack(fill=tk.X, padx=12, pady=(10, 4))

        tk.Label(bar, text="PERSONAGEM:", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO_SEC, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
        self.var_nome = tk.StringVar(value=self.personagem.nome)
        tk.Entry(bar, textvariable=self.var_nome, width=18, bg=tema.COR_CARD, fg=tema.COR_TEXTO, insertbackground="white").pack(side=tk.LEFT, padx=(4, 10))

        self.var_raca = tk.StringVar(value=self.personagem.raca.value)
        ttk.Combobox(bar, textvariable=self.var_raca, values=[r.value for r in RacaTipo], width=13, state="readonly").pack(side=tk.LEFT, padx=3)

        self.var_classe = tk.StringVar(value=self.personagem.classe.value)
        ttk.Combobox(bar, textvariable=self.var_classe, values=[c.value for c in ClasseTipo], width=12, state="readonly").pack(side=tk.LEFT, padx=3)

        self.var_arquetipo = tk.StringVar(value=self.personagem.arquetipo.value)
        ttk.Combobox(bar, textvariable=self.var_arquetipo, values=[a.value for a in ArquetipoTipo], width=24, state="readonly").pack(side=tk.LEFT, padx=3)

        tk.Label(bar, text="NEM:", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO_SEC).pack(side=tk.LEFT, padx=(8, 2))
        self.var_nem = tk.IntVar(value=self.personagem.nem)
        tk.Spinbox(bar, from_=0, to=100, increment=5, textvariable=self.var_nem, width=4, bg=tema.COR_CARD, fg=tema.COR_TEXTO).pack(side=tk.LEFT)

        tk.Button(bar, text="Recalcular", command=self._acao_recalcular_origens, bg="#333333", fg="white", relief=tk.FLAT, padx=8).pack(side=tk.LEFT, padx=6)
        tk.Button(bar, text="Salvar", command=self._acao_salvar, bg=tema.COR_CARMIM, fg="white", relief=tk.FLAT, padx=10).pack(side=tk.LEFT, padx=3)
        tk.Button(bar, text="Carregar", command=self._acao_carregar, bg="#333333", fg="white", relief=tk.FLAT, padx=10).pack(side=tk.LEFT, padx=3)

        self.lbl_status_save = tk.Label(bar, text="", bg=tema.COR_BLOCO, fg=tema.COR_OURO, font=("Segoe UI", 9))
        self.lbl_status_save.pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # ABA 1: FICHA & COMBATE
    # ------------------------------------------------------------------
    def _construir_aba_ficha(self) -> None:
        col_esq = tk.Frame(self.aba_ficha, bg=tema.COR_FUNDO)
        col_esq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8), pady=6)

        col_dir = tk.Frame(self.aba_ficha, bg=tema.COR_BLOCO, padx=10, pady=10)
        col_dir.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0), pady=6)

        # --- Bloco Atributos ---
        bloco_attr = tk.LabelFrame(col_esq, text=" ATRIBUTOS (Clique para Rolar) ", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, padx=8, pady=8)
        bloco_attr.pack(fill=tk.X, pady=(0, 8))

        self.vars_atributos: Dict[AtributoTipo, tk.IntVar] = {}
        siglas = [
            (AtributoTipo.FORCA, "FOR"),
            (AtributoTipo.AGILIDADE, "AGI"),
            (AtributoTipo.INTELECTO, "INT"),
            (AtributoTipo.VIGOR, "VIG"),
            (AtributoTipo.PRESENCA, "PRE"),
        ]
        for attr, sigla in siglas:
            card = tk.Frame(bloco_attr, bg=tema.COR_CARD, padx=10, pady=8, highlightbackground=tema.COR_BORDA, highlightthickness=1)
            card.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=4)
            tk.Button(
                card,
                text=sigla,
                command=lambda a=attr: self._acao_rolar_atributo(a),
                bg=tema.COR_CARMIM,
                fg="white",
                relief=tk.FLAT,
                font=("Segoe UI", 10, "bold"),
            ).pack(fill=tk.X)
            var = tk.IntVar(value=1)
            self.vars_atributos[attr] = var
            sp = tk.Spinbox(card, from_=0, to=20, textvariable=var, width=4, justify="center", bg=tema.COR_BLOCO, fg="white", command=self._atualizar_defesa_ui)
            sp.pack(pady=(6, 0))

        # --- Bloco Status Vitais ---
        bloco_status = tk.LabelFrame(col_esq, text=" STATUS VITAIS ", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, padx=8, pady=8)
        bloco_status.pack(fill=tk.X, pady=(0, 8))

        self.var_pv = tk.IntVar(value=20)
        self.var_ka = tk.IntVar(value=10)
        self.var_san = tk.IntVar(value=15)
        self.var_margem = tk.IntVar(value=0)

        for label, var, cor in [
            ("VIDA (PV)", self.var_pv, tema.COR_VIDA),
            ("SANIDADE", self.var_san, tema.COR_SANIDADE),
            ("KA (ESFORÇO)", self.var_ka, tema.COR_KA),
        ]:
            linha = tk.Frame(bloco_status, bg=cor, padx=10, pady=5)
            linha.pack(fill=tk.X, pady=2)
            tk.Label(linha, text=label, bg=cor, fg="white", font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT)
            tk.Entry(linha, textvariable=var, width=6, justify="center", bg=tema.COR_CARD, fg="white").pack(side=tk.RIGHT)

        # --- Bloco Defesa Passiva & Armadura / Pontos de Forja ---
        bloco_def = tk.LabelFrame(col_esq, text=" DEFESA PASSIVA & PONTOS DE FORJA ", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, padx=8, pady=8)
        bloco_def.pack(fill=tk.X, pady=(0, 8))

        topo_def = tk.Frame(bloco_def, bg=tema.COR_BLOCO)
        topo_def.pack(fill=tk.X)
        self.lbl_defesa = tk.Label(topo_def, text="DEF: 0", bg=tema.COR_CARD, fg=tema.COR_OURO, font=("Segoe UI", 16, "bold"), padx=14, pady=6)
        self.lbl_defesa.pack(side=tk.LEFT, padx=(0, 10))

        self.var_tier = tk.StringVar(value=TierArmadura.NENHUMA.value)
        cb_tier = ttk.Combobox(topo_def, textvariable=self.var_tier, values=[t.value for t in TierArmadura], width=18, state="readonly")
        cb_tier.pack(side=tk.LEFT, padx=4)
        cb_tier.bind("<<ComboboxSelected>>", lambda _e: self._acao_trocar_armadura())

        tk.Label(topo_def, text="Outros:", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO_SEC).pack(side=tk.LEFT, padx=(8, 2))
        self.var_def_outros = tk.IntVar(value=0)
        tk.Spinbox(topo_def, from_=0, to=20, textvariable=self.var_def_outros, width=4, command=self._atualizar_defesa_ui).pack(side=tk.LEFT)

        tk.Label(topo_def, text="Margem Crít:", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO_SEC).pack(side=tk.LEFT, padx=(8, 2))
        tk.Spinbox(topo_def, from_=0, to=10, textvariable=self.var_margem, width=3).pack(side=tk.LEFT)

        self.lbl_debuff_armadura = tk.Label(bloco_def, text="", bg=tema.COR_BLOCO, fg="#ff9966", anchor="w", wraplength=520, justify=tk.LEFT)
        self.lbl_debuff_armadura.pack(fill=tk.X, pady=(6, 4))

        barra_pf = tk.Frame(bloco_def, bg=tema.COR_BLOCO)
        barra_pf.pack(fill=tk.X)
        self.var_melhoria_forja = tk.StringVar(value="defesa_passiva")
        ttk.Combobox(barra_pf, textvariable=self.var_melhoria_forja, values=list(CATALOGO_MELHORIAS_FORJA.keys()), width=20, state="readonly").pack(side=tk.LEFT)
        tk.Button(barra_pf, text="+ Instalar PF", command=self._acao_instalar_forja, bg="#335533", fg="white", relief=tk.FLAT).pack(side=tk.LEFT, padx=5)
        self.lbl_pf = tk.Label(barra_pf, text="PF: 0/0", bg=tema.COR_BLOCO, fg=tema.COR_OURO)
        self.lbl_pf.pack(side=tk.RIGHT)

        # --- Terminal de Rolagens ---
        bloco_log = tk.LabelFrame(col_esq, text=" TERMINAL DE ROLAGENS (STEP SYSTEM) ", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, padx=8, pady=8)
        bloco_log.pack(fill=tk.BOTH, expand=True)
        self.txt_log = tk.Text(bloco_log, height=9, bg="#101010", fg=tema.COR_TEXTO, font=("Consolas", 10), state=tk.DISABLED)
        self.txt_log.pack(fill=tk.BOTH, expand=True)

        # --- Coluna Direita: Lista Rolável de 29 Perícias ---
        tk.Label(col_dir, text="PERÍCIAS (Clique no nome para rolar Atributo + Perícia)", bg=tema.COR_BLOCO, fg=tema.COR_OURO, font=("Segoe UI", 10, "bold")).pack(pady=(0, 6))

        canvas = tk.Canvas(col_dir, bg=tema.COR_BLOCO, highlightthickness=0)
        scrollbar = ttk.Scrollbar(col_dir, orient="vertical", command=canvas.yview)
        self.frame_pericias = tk.Frame(canvas, bg=tema.COR_BLOCO)
        self.frame_pericias.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.frame_pericias, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.vars_pericias: Dict[str, tk.IntVar] = {}
        for chave, (nome_exib, attr) in sorted(CATALOGO_PERICIAS.items(), key=lambda x: x[1][0]):
            linha = tk.Frame(self.frame_pericias, bg=tema.COR_CARD, padx=8, pady=3)
            linha.pack(fill=tk.X, pady=1)
            tk.Button(
                linha,
                text=f"{nome_exib} ({attr.value[:3].upper()})",
                command=lambda c=chave: self._acao_rolar_pericia(c),
                bg=tema.COR_CARD,
                fg=tema.COR_TEXTO,
                activebackground=tema.COR_CARMIM,
                activeforeground="white",
                relief=tk.FLAT,
                anchor="w",
                width=26,
            ).pack(side=tk.LEFT)
            var = tk.IntVar(value=0)
            self.vars_pericias[chave] = var
            tk.Spinbox(linha, from_=0, to=20, textvariable=var, width=4, bg=tema.COR_BLOCO, fg="white").pack(side=tk.RIGHT)

    # ------------------------------------------------------------------
    # ABA 2: ENGENHARIA ARCANA & CORRUPÇÃO
    # ------------------------------------------------------------------
    def _construir_aba_magia(self) -> None:
        esq = tk.LabelFrame(self.aba_magia, text=" CONSTRUTOR MODULAR DE MAGIAS ", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, padx=10, pady=10)
        esq.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        dir_frame = tk.LabelFrame(self.aba_magia, text=" GRIMÓRIO & GRAU EXTREMO ", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, padx=10, pady=10)
        dir_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.var_mag_nome = tk.StringVar(value="Lança de Fogo Negro")
        self.var_mag_principio = tk.StringVar(value=PrincipioKa.CARMIM.value)
        self.var_mag_area = tk.BooleanVar(value=False)
        self.var_mag_dado = tk.StringVar(value="8")
        self.var_mag_qtd_dados = tk.IntVar(value=2)
        self.vars_mag_mods: Dict[str, tk.BooleanVar] = {}

        tk.Label(esq, text="Nome da Magia:", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO).pack(anchor="w")
        tk.Entry(esq, textvariable=self.var_mag_nome, bg=tema.COR_CARD, fg="white").pack(fill=tk.X, pady=2)

        row1 = tk.Frame(esq, bg=tema.COR_BLOCO)
        row1.pack(fill=tk.X, pady=4)
        ttk.Combobox(row1, textvariable=self.var_mag_principio, values=[p.value for p in PrincipioKa], width=14, state="readonly").pack(side=tk.LEFT, padx=2)
        tk.Spinbox(row1, from_=0, to=10, textvariable=self.var_mag_qtd_dados, width=4).pack(side=tk.LEFT, padx=2)
        ttk.Combobox(row1, textvariable=self.var_mag_dado, values=["4", "6", "8", "10", "12", "20"], width=5, state="readonly").pack(side=tk.LEFT, padx=2)
        tk.Checkbutton(row1, text="Dano em Área", variable=self.var_mag_area, bg=tema.COR_BLOCO, fg="white", selectcolor=tema.COR_CARD).pack(side=tk.LEFT, padx=8)

        tk.Label(esq, text="Modificadores Arcanos:", bg=tema.COR_BLOCO, fg=tema.COR_OURO).pack(anchor="w", pady=(6, 2))
        for mod_id, (nome_m, custo_m, _desc) in list(MODIFICADORES_MAGIA.items())[:10]:
            v = tk.BooleanVar(value=False)
            self.vars_mag_mods[mod_id] = v
            tk.Checkbutton(esq, text=f"{nome_m} ({custo_m} PC)", variable=v, bg=tema.COR_BLOCO, fg=tema.COR_TEXTO, selectcolor=tema.COR_CARD, anchor="w").pack(fill=tk.X)

        tk.Button(esq, text="Forjar & Salvar Magia", command=self._acao_criar_magia, bg=tema.COR_CARMIM, fg="white", relief=tk.FLAT, pady=6).pack(fill=tk.X, pady=8)

        self.lista_magias = tk.Listbox(dir_frame, bg=tema.COR_CARD, fg=tema.COR_TEXTO, height=10)
        self.lista_magias.pack(fill=tk.X, pady=4)
        tk.Button(dir_frame, text="Conjurar Magia Selecionada", command=self._acao_conjurar_magia, bg=tema.COR_SANIDADE, fg="white", relief=tk.FLAT, pady=6).pack(fill=tk.X, pady=4)

        tk.Label(dir_frame, text="GRAU EXTREMO (ACEITAÇÃO TOTAL):", bg=tema.COR_BLOCO, fg="#ff4444", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 4))
        self.var_grau_extremo = tk.StringVar(value=PrincipioKa.NEXUS.value)
        ttk.Combobox(dir_frame, textvariable=self.var_grau_extremo, values=[p.value for p in PrincipioKa], state="readonly").pack(fill=tk.X)
        tk.Button(dir_frame, text="Aceitar Corrupção Absoluta", command=self._acao_aceitar_grau_extremo, bg="#550000", fg="white", relief=tk.FLAT, pady=5).pack(fill=tk.X, pady=6)

        self.txt_magia_log = tk.Text(dir_frame, height=9, bg="#101010", fg=tema.COR_TEXTO, font=("Consolas", 9))
        self.txt_magia_log.pack(fill=tk.BOTH, expand=True)

    # ------------------------------------------------------------------
    # ABA 3: OFÍCIOS & PLANTAS DE KA
    # ------------------------------------------------------------------
    def _construir_aba_oficios(self) -> None:
        controles = tk.Frame(self.aba_oficios, bg=tema.COR_BLOCO, padx=12, pady=12)
        controles.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        guia = tk.LabelFrame(self.aba_oficios, text=" COMPÊNDIO DE PLANTAS GERADORAS DE KA ", bg=tema.COR_BLOCO, fg=tema.COR_OURO, padx=10, pady=10)
        guia.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=8, pady=8)

        self.var_oficio_dt = tk.IntVar(value=15)
        self.var_ferramenta = tk.StringVar(value=NivelFerramenta.INICIAL.value)

        tk.Label(controles, text="DT do Local / Receita:", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO).pack(anchor="w")
        tk.Spinbox(controles, from_=5, to=30, textvariable=self.var_oficio_dt, width=6).pack(anchor="w", pady=4)

        tk.Label(controles, text="Ferramenta (Mineração):", bg=tema.COR_BLOCO, fg=tema.COR_TEXTO).pack(anchor="w")
        ttk.Combobox(controles, textvariable=self.var_ferramenta, values=[f.value for f in NivelFerramenta], state="readonly").pack(fill=tk.X, pady=4)

        for texto, cmd in [
            ("Executar Alquimia (1d20 + Ciências/Ocultismo)", self._acao_alquimia),
            ("Executar Colheita - Planta de Poção (Gasta 1/2 Ka)", lambda: self._acao_colheita("pocao")),
            ("Executar Colheita - Comestível (Gasta 1/2 Ka)", lambda: self._acao_colheita("comestivel")),
            ("Executar Forja (1d20 + Profissão)", self._acao_forja),
            ("Executar Mineração (1d20 + FOR + Ferramenta + 1d100)", self._acao_mineracao),
        ]:
            tk.Button(controles, text=texto, command=cmd, bg=tema.COR_CARMIM, fg="white", relief=tk.FLAT, pady=6).pack(fill=tk.X, pady=4)

        self.txt_oficio_log = tk.Text(controles, height=10, bg="#101010", fg=tema.COR_TEXTO, font=("Consolas", 9))
        self.txt_oficio_log.pack(fill=tk.BOTH, expand=True, pady=(8, 0))

        txt_plantas = tk.Text(guia, bg=tema.COR_CARD, fg=tema.COR_TEXTO, font=("Segoe UI", 9), wrap=tk.WORD)
        txt_plantas.pack(fill=tk.BOTH, expand=True)
        for nome_p, desc_p in PLANTAS_DE_KA.items():
            txt_plantas.insert(tk.END, f"• {nome_p}: {desc_p}\n\n")
        txt_plantas.configure(state=tk.DISABLED)

    # ------------------------------------------------------------------
    # SINCRONIZAÇÃO & AÇÕES
    # ------------------------------------------------------------------
    def _sincronizar_personagem_com_tela(self) -> None:
        self.personagem.nome = self.var_nome.get().strip() or "Sem Nome"
        self.personagem.raca = RacaTipo(self.var_raca.get())
        self.personagem.classe = ClasseTipo(self.var_classe.get())
        self.personagem.arquetipo = ArquetipoTipo(self.var_arquetipo.get())
        self.personagem.nem = int(self.var_nem.get())
        self.personagem.defesa_outros = int(self.var_def_outros.get())
        self.personagem.margem_ameaca_base = int(self.var_margem.get())

        for attr, var in self.vars_atributos.items():
            setattr(self.personagem.atributos, attr.value, int(var.get()))
        for chave, var in self.vars_pericias.items():
            self.personagem.pericias.obter(chave).definir_valor_direto(int(var.get()))
        if self.personagem.status:
            self.personagem.status.pv.atual = int(self.var_pv.get())
            self.personagem.status.ka.atual = int(self.var_ka.get())
            self.personagem.status.sanidade.atual = int(self.var_san.get())

    def _sincronizar_tela_com_personagem(self) -> None:
        self.var_nome.set(self.personagem.nome)
        self.var_raca.set(self.personagem.raca.value)
        self.var_classe.set(self.personagem.classe.value)
        self.var_arquetipo.set(self.personagem.arquetipo.value)
        self.var_nem.set(self.personagem.nem)
        self.var_tier.set(self.personagem.armadura.tier.value)
        self.var_def_outros.set(self.personagem.defesa_outros)
        self.var_margem.set(self.personagem.margem_ameaca_base)

        for attr, var in self.vars_atributos.items():
            var.set(getattr(self.personagem.atributos, attr.value))
        for chave, var in self.vars_pericias.items():
            var.set(self.personagem.pericias.obter(chave).valor_total)
        if self.personagem.status:
            self.var_pv.set(self.personagem.status.pv.atual)
            self.var_ka.set(self.personagem.status.ka.atual)
            self.var_san.set(self.personagem.status.sanidade.atual)
        self._atualizar_defesa_ui()
        self._recarregar_lista_magias()

    def _atualizar_defesa_ui(self) -> None:
        self._sincronizar_personagem_com_tela()
        self.lbl_defesa.config(text=f"DEF: {self.personagem.defesa_passiva}")
        debuff = self.personagem.armadura.obter_debuff(self.personagem.arquetipo)
        self.lbl_debuff_armadura.config(text=f"Debuff ({debuff.titulo}): {debuff.descricao}")
        self.lbl_pf.config(
            text=f"PF: {self.personagem.armadura.pontos_forja_gastos}/{self.personagem.armadura.pontos_forja_totais}"
        )

    def _log(self, texto: str) -> None:
        self.txt_log.configure(state=tk.NORMAL)
        self.txt_log.insert("1.0", texto + "\n" + ("-" * 52) + "\n")
        self.txt_log.configure(state=tk.DISABLED)

    def _acao_recalcular_origens(self) -> None:
        self._sincronizar_personagem_com_tela()
        self.personagem.recalcular_status_vitais()
        self._sincronizar_tela_com_personagem()
        self._log(f"Vitais recalculados para {self.personagem.classe.value} (NEM {self.personagem.nem}).")

    def _acao_trocar_armadura(self) -> None:
        self.personagem.armadura.tier = TierArmadura(self.var_tier.get())
        self.personagem.armadura.melhorias_ids.clear()
        self._atualizar_defesa_ui()

    def _acao_instalar_forja(self) -> None:
        ok, msg = self.personagem.armadura.adicionar_melhoria(self.var_melhoria_forja.get())
        self._atualizar_defesa_ui()
        self._log(msg if ok else f"[ERRO FORJA] {msg}")

    def _acao_rolar_atributo(self, attr: AtributoTipo) -> None:
        self._sincronizar_personagem_com_tela()
        fadiga = self.personagem.status.nivel_fadiga if self.personagem.status else 0
        nivel = self.personagem.atributos.obter(attr, fadiga)
        total, dados, notacao = self.motor_rolagem.rolar_apenas_atributo(nivel)
        self._log(f"[ATRIBUTO {attr.value.upper()} Nv.{nivel} | {notacao}] Dados: {dados} -> TOTAL: {total}")

    def _acao_rolar_pericia(self, chave: str) -> None:
        self._sincronizar_personagem_com_tela()
        res = self.motor_rolagem.rolar_pericia_personagem(self.personagem, chave)
        per = self.personagem.pericias.obter(chave)
        dts = self.motor_rolagem.calcular_dts_estatisticas(
            getattr(self.personagem.atributos, per.atributo_base.value), per.valor_total
        )
        tag = ""
        if res.estado == EstadoRolagem.FALHA_CRITICA:
            tag = " >>> FALHA CRÍTICA! (CORRUPÇÃO)"
        elif res.estado == EstadoRolagem.SUCESSO_CRITICO:
            tag = " >>> SUCESSO CRÍTICO! (APOTEOSE)"
        self._log(
            f"[{per.nome.upper()}] Attr({res.notacao_atributo})={res.total_atributo} + Per({res.notacao_pericia})={res.total_pericia}\n"
            f"TOTAL: {res.total_final} / Máx:{res.maximo_possivel}{tag}\n"
            f"DTs Sugeridas -> Fácil:{dts.facil} | Normal:{dts.normal} | Difícil:{dts.dificil} | Épico:{dts.epico}"
        )

    def _acao_salvar(self) -> None:
        self._sincronizar_personagem_com_tela()
        msg = self.repo_personagem.salvar(self.personagem)
        self.lbl_status_save.config(text=msg)

    def _acao_carregar(self) -> None:
        nome = self.var_nome.get().strip()
        carregado = self.repo_personagem.carregar(nome)
        if not carregado:
            messagebox.showwarning("Johann", f"Personagem '{nome}' não encontrado no SQLite.")
            return
        self.personagem = carregado
        self._sincronizar_tela_com_personagem()
        self.lbl_status_save.config(text=f"Ficha '{nome}' carregada!")

    def _recarregar_lista_magias(self) -> None:
        self.magias = self.repo_magia.listar_por_personagem(self.personagem.nome)
        self.lista_magias.delete(0, tk.END)
        for m in self.magias:
            self.lista_magias.insert(tk.END, f"{m.nome} [{m.principio.value}] ({m.notacao_dano} | {m.custo_ka} Ka)")

    def _acao_criar_magia(self) -> None:
        self._sincronizar_personagem_com_tela()
        dado = TipoDado(int(self.var_mag_dado.get()))
        dados = [dado] * int(self.var_mag_qtd_dados.get())
        mods = [k for k, v in self.vars_mag_mods.items() if v.get()]
        magia = MagiaModular(
            nome=self.var_mag_nome.get().strip() or "Feitiço Sem Nome",
            principio=PrincipioKa(self.var_mag_principio.get()),
            nem_requerido=self.personagem.nem,
            em_area=self.var_mag_area.get(),
            dados_dano=dados,
            modificadores=mods,
        )
        ok, msg = magia.validar_orcamento()
        if not ok:
            cat, pc, _ = obter_orcamento_por_nem(self.personagem.nem)
            messagebox.showerror("Orçamento Arcano", f"{msg}\nFaixa atual: {cat} ({pc} PC).")
            return
        self.repo_personagem.salvar(self.personagem)
        self.repo_magia.salvar(self.personagem.nome, magia)
        self._recarregar_lista_magias()
        self.txt_magia_log.insert("1.0", f"[FORJADA] {magia.nome}: {msg}\n")

    def _acao_conjurar_magia(self) -> None:
        sel = self.lista_magias.curselection()
        if not sel:
            return
        self._sincronizar_personagem_com_tela()
        magia = self.magias[sel[0]]
        res = self.motor_magia.conjurar(self.personagem, magia)
        self._sincronizar_tela_com_personagem()
        self.txt_magia_log.insert(
            "1.0",
            f"[CONJURAÇÃO] {res['mensagem']} | Dano: {res.get('dano_total', 0)} | Crítico: {res.get('efeito_critico')}\n",
        )

    def _acao_aceitar_grau_extremo(self) -> None:
        principio = PrincipioKa(self.var_grau_extremo.get())
        msg = self.personagem.aceitar_grau_extremo(principio)
        self._sincronizar_tela_com_personagem()
        self.txt_magia_log.insert("1.0", f"!!! {msg} !!!\n")

    def _log_oficio(self, res: dict) -> None:
        self._sincronizar_tela_com_personagem()
        self.txt_oficio_log.insert("1.0", f"[{res['oficio']}] Total {res['total']} vs DT {res['dt']} -> {res['resultado']}\n")

    def _acao_alquimia(self) -> None:
        self._sincronizar_personagem_com_tela()
        self._log_oficio(self.oficio_alquimia.executar(self.personagem, dt=int(self.var_oficio_dt.get())))

    def _acao_colheita(self, tipo: str) -> None:
        self._sincronizar_personagem_com_tela()
        self._log_oficio(self.oficio_colheita.executar(self.personagem, tipo_alvo=tipo, dt=int(self.var_oficio_dt.get())))

    def _acao_forja(self) -> None:
        self._sincronizar_personagem_com_tela()
        self._log_oficio(self.oficio_forja.executar(self.personagem, dt=int(self.var_oficio_dt.get())))

    def _acao_mineracao(self) -> None:
        self._sincronizar_personagem_com_tela()
        ferr = NivelFerramenta(self.var_ferramenta.get())
        self._log_oficio(self.oficio_mineracao.executar(self.personagem, ferramenta=ferr, dt=int(self.var_oficio_dt.get())))
