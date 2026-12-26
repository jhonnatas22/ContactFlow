"""Interface gráfica (CustomTkinter). Não acessa o banco diretamente."""

import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from banco_dados import ErroBancoDados
from contato import CATEGORIAS, Contato
from exportacao import exportar_csv, importar_csv
from gerenciador import ORDENACOES, GerenciadorContatos
from validacoes import ErroValidacao

PASTA_ICONES = Path(__file__).resolve().parent / "assets" / "icons"

# Cor e símbolo de cada categoria.
ESTILO_CATEGORIAS = {
    "Pessoal": ("#3B82F6", "●"),
    "Família": ("#EC4899", "♥"),
    "Amigos": ("#10B981", "☺"),
    "Trabalho": ("#F97316", "■"),
    "Faculdade": ("#8B5CF6", "✎"),
    "Outros": ("#6B7280", "◆"),
}

# Cores no formato (tema claro, tema escuro).
FUNDO = ("#F1F5F9", "#0F172A")
CARTAO = ("#FFFFFF", "#1E293B")
TEXTO = ("#0F172A", "#F1F5F9")
TEXTO_SUAVE = ("#64748B", "#94A3B8")
DESTAQUE = ("#4F46E5", "#6366F1")
DESTAQUE_HOVER = ("#4338CA", "#4F46E5")
NEUTRO = ("#E2E8F0", "#334155")
NEUTRO_HOVER = ("#CBD5E1", "#475569")
PERIGO = ("#DC2626", "#B91C1C")
DOURADO = ("#D97706", "#FBBF24")

TODAS = "Todas as categorias"


def fonte(tamanho=13, negrito=False):
    return ctk.CTkFont(size=tamanho, weight="bold" if negrito else "normal")


def botao(master, texto, comando, tipo="primario", **opcoes):
    """Cria botões com o mesmo visual em todo o sistema."""
    cores = {
        "primario": (DESTAQUE, DESTAQUE_HOVER, "#FFFFFF"),
        "neutro": (NEUTRO, NEUTRO_HOVER, TEXTO),
        "perigo": (PERIGO, ("#B91C1C", "#991B1B"), "#FFFFFF"),
    }[tipo]
    opcoes.setdefault("height", 34)
    return ctk.CTkButton(master, text=texto, command=comando, fg_color=cores[0],
                         hover_color=cores[1], text_color=cores[2], **opcoes)


def seletor(master, valores, **opcoes):
    """Caixa de seleção nas cores do sistema."""
    return ctk.CTkOptionMenu(master, values=list(valores), fg_color=DESTAQUE,
                             button_color=DESTAQUE_HOVER,
                             button_hover_color=DESTAQUE_HOVER,
                             text_color="#FFFFFF", **opcoes)


def marcador(master, texto, **opcoes):
    """Caixa de marcar nas cores do sistema."""
    return ctk.CTkCheckBox(master, text=texto, fg_color=DESTAQUE,
                           hover_color=DESTAQUE_HOVER, **opcoes)


def rotulo(master, texto, tamanho=13, negrito=False, cor=TEXTO, **opcoes):
    opcoes.setdefault("anchor", "w")
    return ctk.CTkLabel(master, text=texto, font=fonte(tamanho, negrito),
                        text_color=cor, **opcoes)


class ListaContatos(ctk.CTkFrame):
    """Tabela de contatos. Usa Treeview, que continua rápida com muitos registros."""

    COLUNAS = (("favorito", "★", 40), ("telefone", "Telefone", 140),
               ("categoria", "Categoria", 100))

    def __init__(self, master, ao_selecionar, ao_abrir):
        super().__init__(master, fg_color=CARTAO, corner_radius=12)
        self._ao_selecionar = ao_selecionar
        self._marcadores = {cat: self._criar_marcador(cor)
                            for cat, (cor, _) in ESTILO_CATEGORIAS.items()}

        self._tabela = ttk.Treeview(self, style="Contatos.Treeview", selectmode="browse",
                                    columns=[c[0] for c in self.COLUNAS])
        self._tabela.heading("#0", text="Nome", anchor="w")
        for chave, titulo, _ in self.COLUNAS:
            self._tabela.heading(chave, text=titulo, anchor="w")

        barra = ctk.CTkScrollbar(self, command=self._tabela.yview)
        self._tabela.configure(yscrollcommand=barra.set)
        self._tabela.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=8)
        barra.pack(side="right", fill="y", padx=4, pady=8)

        self._tabela.bind("<<TreeviewSelect>>", self._selecionou)
        self._tabela.bind("<Double-1>", lambda e: self._tabela.identify_row(e.y)
                          and ao_abrir(int(self._tabela.identify_row(e.y))))
        self.aplicar_tema()

    def _criar_marcador(self, cor):
        imagem = tk.PhotoImage(master=self, width=12, height=12)
        for y in range(12):
            for x in range(12):
                if (x - 5.5) ** 2 + (y - 5.5) ** 2 <= 30:
                    imagem.put(cor, (x, y))
        return imagem

    def aplicar_tema(self):
        """O Treeview é do ttk, então cores e escala são ajustadas manualmente."""
        escuro = ctk.get_appearance_mode() == "Dark"
        i = 1 if escuro else 0
        escala = ctk.ScalingTracker.get_widget_scaling(self)
        estilo = ttk.Style(self)
        estilo.theme_use("clam")
        estilo.layout("Contatos.Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
        estilo.configure("Contatos.Treeview", background=CARTAO[i], borderwidth=0,
                         fieldbackground=CARTAO[i], foreground=TEXTO[i],
                         rowheight=int(34 * escala), font=("Segoe UI", -int(13 * escala)))
        estilo.configure("Contatos.Treeview.Heading", background=NEUTRO[i], relief="flat",
                         foreground=TEXTO[i], font=("Segoe UI", -int(12 * escala), "bold"))
        estilo.map("Contatos.Treeview.Heading", background=[("active", NEUTRO_HOVER[i])])
        estilo.map("Contatos.Treeview", background=[("selected", DESTAQUE[i])],
                   foreground=[("selected", "#FFFFFF")])
        self._tabela.column("#0", width=int(200 * escala), minwidth=int(140 * escala))
        for chave, _, largura in self.COLUNAS:
            self._tabela.column(chave, width=int(largura * escala), stretch=False)

    def preencher(self, contatos, selecionado=None):
        self._tabela.delete(*self._tabela.get_children())
        for c in contatos:
            self._tabela.insert(
                "", "end", iid=str(c.id), text=f"  {c.nome}",
                image=self._marcadores.get(c.categoria, self._marcadores["Outros"]),
                values=("★" if c.favorito else "", c.telefone, c.categoria))
        if selecionado is not None and self._tabela.exists(str(selecionado)):
            self._tabela.selection_set(str(selecionado))
            self._tabela.see(str(selecionado))

    def _selecionou(self, _evento):
        selecao = self._tabela.selection()
        if selecao:
            self._ao_selecionar(int(selecao[0]))


class PainelInicial(ctk.CTkScrollableFrame):
    """Tela inicial com os totais e os últimos cadastros."""

    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        resumo = app.gerenciador.resumo()

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.pack(fill="x", pady=(0, 16))
        rotulo(topo, "Início", 24, True).pack(side="left")
        botao(topo, "+  Adicionar contato", app.novo_contato).pack(side="right", padx=4)

        cartoes = ctk.CTkFrame(self, fg_color="transparent")
        cartoes.pack(fill="x")
        dados = (("Total de contatos", "total", "#4F46E5"),
                 ("Pessoais", "pessoais", "#3B82F6"),
                 ("Profissionais", "profissionais", "#F97316"),
                 ("Favoritos ★", "favoritos", "#D97706"))
        for coluna, (titulo, chave, cor) in enumerate(dados):
            cartoes.grid_columnconfigure(coluna, weight=1, uniform="cartao")
            cartao = ctk.CTkFrame(cartoes, fg_color=CARTAO, corner_radius=12)
            cartao.grid(row=0, column=coluna, sticky="ew", padx=5)
            ctk.CTkFrame(cartao, height=5, fg_color=cor).pack(fill="x", padx=14, pady=(12, 0))
            rotulo(cartao, str(resumo[chave]), 34, True).pack(fill="x", padx=16)
            rotulo(cartao, titulo, cor=TEXTO_SUAVE).pack(fill="x", padx=16, pady=(0, 14))
        rotulo(self, "Pessoais: Pessoal, Família e Amigos  •  Profissionais: Trabalho e "
                     "Faculdade", 11, cor=TEXTO_SUAVE).pack(fill="x", padx=8, pady=(6, 0))

        categorias = ctk.CTkFrame(self, fg_color=CARTAO, corner_radius=12)
        categorias.pack(fill="x", padx=5, pady=14)
        for coluna, (nome, total) in enumerate(resumo["por_categoria"].items()):
            cor, simbolo = ESTILO_CATEGORIAS[nome]
            categorias.grid_columnconfigure(coluna, weight=1, uniform="categoria")
            botao(categorias, f"{simbolo}  {nome}: {total}",
                  lambda n=nome: app.mostrar_contatos(categoria=n), "neutro",
                  width=90).grid(row=0, column=coluna, padx=5, pady=12, sticky="ew")

        recentes = ctk.CTkFrame(self, fg_color=CARTAO, corner_radius=12)
        recentes.pack(fill="x", padx=5)
        rotulo(recentes, "Últimos contatos cadastrados", 16, True).pack(
            fill="x", padx=16, pady=(14, 6))
        if not resumo["ultimos"]:
            rotulo(recentes, "Nenhum contato ainda. Clique em “Adicionar contato”.",
                   cor=TEXTO_SUAVE).pack(fill="x", padx=16, pady=(0, 14))
        for c in resumo["ultimos"]:
            cor, simbolo = ESTILO_CATEGORIAS.get(c.categoria, ESTILO_CATEGORIAS["Outros"])
            linha = ctk.CTkFrame(recentes, fg_color="transparent")
            linha.pack(fill="x", padx=12, pady=3)
            rotulo(linha, simbolo, 16, cor=cor, width=28, anchor="center").pack(side="left")
            nome = c.nome + ("  ★" if c.favorito else "")
            rotulo(linha, nome, negrito=True).pack(side="left", padx=6)
            botao(linha, "Ver", lambda i=c.id: app.mostrar_contatos(selecionado=i),
                  "neutro", width=60, height=28).pack(side="right")
            rotulo(linha, c.data_formatada, cor=TEXTO_SUAVE).pack(side="right", padx=12)
        ctk.CTkFrame(recentes, height=8, fg_color="transparent").pack()


class TelaContatos(ctk.CTkFrame):
    """Lista com pesquisa, filtros e detalhes. Também serve como tela de favoritos."""

    def __init__(self, master, app, favoritos=False, categoria=None, selecionado=None):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.somente_favoritos = favoritos
        self._selecionado = selecionado
        self._busca_agendada = None

        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=2, minsize=290)
        self.grid_rowconfigure(2, weight=1)

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        rotulo(topo, "★  Favoritos" if favoritos else "Contatos", 24, True).pack(side="left")
        botao(topo, "+  Adicionar contato", app.novo_contato).pack(side="right")

        filtros = ctk.CTkFrame(self, fg_color="transparent")
        filtros.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        self._busca = ctk.CTkEntry(
            filtros, height=36,
            placeholder_text="Pesquisar por nome, telefone, e-mail ou empresa…")
        self._busca.pack(side="left", fill="x", expand=True)
        self._busca.bind("<KeyRelease>", self._agendar_busca)
        self._busca.bind("<<Paste>>", self._agendar_busca, add="+")
        self._busca.bind("<<Cut>>", self._agendar_busca, add="+")

        self._categoria = seletor(
            filtros, [TODAS, *CATEGORIAS], width=175, height=36,
            command=lambda _: self.atualizar())
        self._categoria.set(categoria or TODAS)
        self._categoria.pack(side="left", padx=8)
        self._ordem = seletor(
            filtros, ORDENACOES, width=140, height=36,
            command=lambda _: self.atualizar())
        self._ordem.pack(side="left")
        self._so_favoritos = marcador(filtros, "Só favoritos", width=110,
                                      command=self.atualizar)
        if not favoritos:
            self._so_favoritos.pack(side="left", padx=(10, 0))

        self._lista = ListaContatos(self, self._mostrar_detalhes, app.editar_contato)
        self._lista.grid(row=2, column=0, sticky="nsew", padx=(0, 10))
        self._detalhes = ctk.CTkScrollableFrame(self, fg_color=CARTAO, corner_radius=12)
        self._detalhes.grid(row=2, column=1, sticky="nsew")
        self._contagem = rotulo(self, "", 12, cor=TEXTO_SUAVE)
        self._contagem.grid(row=3, column=0, sticky="w", pady=(4, 0))

        self.atualizar()

    def _agendar_busca(self, _evento=None):
        # Espera uma pequena pausa na digitação antes de consultar o banco.
        if self._busca_agendada:
            self.after_cancel(self._busca_agendada)
        self._busca_agendada = self.after(150, self.atualizar)

    def destroy(self):
        if self._busca_agendada:
            self.after_cancel(self._busca_agendada)
        super().destroy()

    def atualizar(self):
        self._busca_agendada = None
        contatos = self.app.gerenciador.pesquisar(
            termo=self._busca.get(),
            categoria=self._categoria.get(),
            somente_favoritos=self.somente_favoritos or bool(self._so_favoritos.get()),
            ordem=self._ordem.get())
        if self._selecionado not in {c.id for c in contatos}:
            self._selecionado = None
        self._lista.preencher(contatos, self._selecionado)
        self._contagem.configure(text=f"{len(contatos)} contato(s) encontrado(s)")
        self._mostrar_detalhes(self._selecionado)

    def aplicar_tema(self):
        self._lista.aplicar_tema()

    def _mostrar_detalhes(self, id_contato):
        self._selecionado = id_contato
        for filho in self._detalhes.winfo_children():
            filho.destroy()
        contato = self.app.gerenciador.obter(id_contato) if id_contato else None
        if contato is None:
            rotulo(self._detalhes, "Selecione um contato\npara ver os detalhes.",
                   cor=TEXTO_SUAVE, anchor="center").pack(fill="x", pady=60)
            return

        cor, simbolo = ESTILO_CATEGORIAS.get(contato.categoria, ESTILO_CATEGORIAS["Outros"])
        ctk.CTkLabel(self._detalhes, text=contato.iniciais, width=68, height=68,
                     corner_radius=34, fg_color=cor, text_color="#FFFFFF",
                     font=fonte(24, True)).pack(pady=(10, 6))
        rotulo(self._detalhes, contato.nome, 18, True, anchor="center",
               wraplength=250).pack(fill="x")
        rotulo(self._detalhes, f"{simbolo}  {contato.categoria}", cor=cor,
               anchor="center").pack(fill="x")
        if contato.favorito:
            rotulo(self._detalhes, "★ Favorito", cor=DOURADO, anchor="center").pack(fill="x")

        acoes = ctk.CTkFrame(self._detalhes, fg_color="transparent")
        acoes.pack(fill="x", pady=10, padx=6)
        acoes.grid_columnconfigure((0, 1), weight=1, uniform="acao")
        favorito = "☆ Desfavoritar" if contato.favorito else "★ Favoritar"
        botoes = (
            (favorito, lambda: self.app.alternar_favorito(contato.id), "neutro"),
            ("✎ Editar", lambda: self.app.editar_contato(contato.id), "primario"),
            ("Copiar telefone", lambda: self.app.copiar(contato.telefone, "Telefone"), "neutro"),
            ("Copiar e-mail", lambda: self.app.copiar(contato.email, "E-mail"), "neutro"),
        )
        for i, (texto, comando, tipo) in enumerate(botoes):
            item = botao(acoes, texto, comando, tipo, width=100)
            item.grid(row=i // 2, column=i % 2, padx=3, pady=3, sticky="ew")
            if texto == "Copiar e-mail" and not contato.email:
                item.configure(state="disabled")

        campos = (("Telefone", contato.telefone), ("E-mail", contato.email),
                  ("Endereço", contato.endereco), ("Cidade", contato.cidade),
                  ("Estado", contato.estado), ("Empresa", contato.empresa),
                  ("Profissão", contato.profissao), ("Observações", contato.observacoes),
                  ("Cadastrado em", contato.data_formatada))
        for titulo, valor in campos:
            rotulo(self._detalhes, titulo, 11, cor=TEXTO_SUAVE).pack(fill="x", padx=10)
            rotulo(self._detalhes, valor or "—", wraplength=250, justify="left").pack(
                fill="x", padx=10, pady=(0, 6))

        botao(self._detalhes, "✕ Excluir contato",
              lambda: self.app.excluir_contato(contato.id), "perigo").pack(
            fill="x", padx=10, pady=10)


class Formulario(ctk.CTkScrollableFrame):
    """Formulário de cadastro e edição."""

    # (atributo, rótulo, linha, coluna, largura em colunas)
    CAMPOS = (
        ("nome", "Nome completo *", 0, 0, 2),
        ("telefone", "Telefone *", 1, 0, 1), ("email", "E-mail", 1, 1, 1),
        ("endereco", "Endereço", 2, 0, 2),
        ("cidade", "Cidade", 3, 0, 1), ("estado", "Estado", 3, 1, 1),
        ("empresa", "Empresa", 4, 0, 1), ("profissao", "Profissão", 4, 1, 1),
    )
    DICAS = {"telefone": "(85) 99999-1234", "email": "nome@dominio.com", "estado": "CE"}

    def __init__(self, master, app, contato=None):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self._original = contato
        self._entradas = {}

        rotulo(self, "Editar contato" if contato else "Novo contato", 24, True).pack(
            fill="x", pady=(0, 12))
        caixa = ctk.CTkFrame(self, fg_color=CARTAO, corner_radius=12)
        caixa.pack(fill="x", padx=(0, 6))
        caixa.grid_columnconfigure((0, 1), weight=1, uniform="campo")

        for chave, titulo, linha, coluna, largura in self.CAMPOS:
            grupo = self._grupo(caixa, titulo, linha, coluna, largura)
            entrada = ctk.CTkEntry(grupo, height=34,
                                   placeholder_text=self.DICAS.get(chave))
            entrada.pack(fill="x")
            if contato and getattr(contato, chave):
                entrada.insert(0, getattr(contato, chave))
            self._entradas[chave] = entrada

        grupo = self._grupo(caixa, "Categoria", 5, 0, 1)
        self._categoria = seletor(grupo, CATEGORIAS, height=34)
        self._categoria.set(contato.categoria if contato else "Pessoal")
        self._categoria.pack(fill="x")
        grupo = self._grupo(caixa, "Destaque", 5, 1, 1)
        self._favorito = marcador(grupo, "★ Marcar como favorito", height=34)
        if contato and contato.favorito:
            self._favorito.select()
        self._favorito.pack(anchor="w")

        grupo = self._grupo(caixa, "Observações", 6, 0, 2)
        self._observacoes = ctk.CTkTextbox(grupo, height=90, border_width=2, wrap="word")
        self._observacoes.pack(fill="x")
        if contato:
            self._observacoes.insert("1.0", contato.observacoes)

        acoes = ctk.CTkFrame(self, fg_color="transparent")
        acoes.pack(fill="x", pady=12, padx=(0, 6))
        rotulo(acoes, "* campos obrigatórios", 11, cor=TEXTO_SUAVE).pack(side="left")
        botao(acoes, "Salvar contato", self.salvar, width=150).pack(side="right")
        botao(acoes, "Cancelar", app.cancelar_formulario, "neutro").pack(side="right", padx=8)

        self._estado_inicial = self._coletar()
        self.after(100, self._focar_nome)

    def _focar_nome(self):
        if self.winfo_exists():
            self._entradas["nome"].focus_set()

    @staticmethod
    def _grupo(master, titulo, linha, coluna, largura):
        grupo = ctk.CTkFrame(master, fg_color="transparent")
        grupo.grid(row=linha, column=coluna, columnspan=largura, sticky="ew",
                   padx=14, pady=6)
        rotulo(grupo, titulo, 12, cor=TEXTO_SUAVE).pack(fill="x")
        return grupo

    def _coletar(self) -> dict:
        dados = {chave: entrada.get().strip() for chave, entrada in self._entradas.items()}
        dados["categoria"] = self._categoria.get()
        dados["favorito"] = bool(self._favorito.get())
        dados["observacoes"] = self._observacoes.get("1.0", "end").strip()
        return dados

    @property
    def alterado(self) -> bool:
        return self._coletar() != self._estado_inicial

    def salvar(self):
        dados = self._coletar()
        if self._original:
            dados.update(id=self._original.id, data_cadastro=self._original.data_cadastro)
        try:
            contato = Contato(**dados)
            if self._original:
                self.app.gerenciador.editar(contato)
            else:
                self.app.gerenciador.cadastrar(contato)
        except ErroValidacao as erro:
            messagebox.showerror("Verifique os dados", str(erro), parent=self.app)
            return
        messagebox.showinfo("Sucesso", "Contato salvo com sucesso!", parent=self.app)
        self.app.mostrar_contatos(selecionado=contato.id, confirmar=False)


class Aplicacao(ctk.CTk):
    """Janela principal: menu lateral e área de conteúdo."""

    def __init__(self, gerenciador: GerenciadorContatos):
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        super().__init__(fg_color=FUNDO)
        self.gerenciador = gerenciador
        self._tela = None
        self._moldura = None
        self._aviso_agendado = None

        self.title("ContactFlow – Agenda de Contatos")
        self.geometry("1180x720")
        self.minsize(1040, 620)
        self._definir_icone()
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._criar_menu()

        self._conteudo = ctk.CTkFrame(self, fg_color="transparent")
        self._conteudo.grid(row=0, column=1, sticky="nsew", padx=18, pady=(16, 0))
        self._aviso = rotulo(self, "", 12, cor=TEXTO_SUAVE)
        self._aviso.grid(row=1, column=1, sticky="w", padx=20, pady=2)

        self.protocol("WM_DELETE_WINDOW", self._fechar)
        self.bind("<Control-n>", lambda _: self.novo_contato())
        self.mostrar_inicio()

    def _definir_icone(self):
        try:
            self._icone = tk.PhotoImage(file=PASTA_ICONES / "contactflow.png")
            self.iconphoto(True, self._icone)
            if self.tk.call("tk", "windowingsystem") == "win32":
                # O CustomTkinter troca o ícone após abrir; definimos o nosso depois.
                self.after(250, lambda: self.iconbitmap(PASTA_ICONES / "contactflow.ico"))
        except tk.TclError:
            pass  # sem o ícone o sistema continua funcionando

    def _criar_menu(self):
        menu = ctk.CTkFrame(self, width=210, corner_radius=0, fg_color=CARTAO)
        menu.grid(row=0, column=0, rowspan=2, sticky="nsew")
        menu.grid_propagate(False)
        menu.pack_propagate(False)
        rotulo(menu, "ContactFlow", 22, True, DESTAQUE, anchor="center").pack(
            fill="x", pady=(24, 24))

        def item(texto, comando, tipo="neutro"):
            botao(menu, texto, comando, tipo, anchor="w", height=38).pack(
                fill="x", padx=14, pady=4)

        item("⌂  Início", self.mostrar_inicio)
        item("☰  Contatos", self.mostrar_contatos)
        item("★  Favoritos", lambda: self.mostrar_contatos(favoritos=True))
        item("+  Novo contato", self.novo_contato, "primario")
        rotulo(menu, "DADOS", 11, True, TEXTO_SUAVE).pack(fill="x", padx=18, pady=(20, 2))
        item("↓  Importar CSV", self.importar)
        item("↑  Exportar CSV", self.exportar)
        item("▣  Fazer backup", self.backup)

        self._tema = ctk.CTkSwitch(menu, text="Tema escuro", command=self._trocar_tema,
                                   progress_color=DESTAQUE)
        self._tema.pack(side="bottom", anchor="w", padx=18, pady=20)

    # ---------- navegação ----------
    def _pode_sair(self) -> bool:
        """Evita perder o que foi digitado no formulário."""
        if isinstance(self._tela, Formulario) and self._tela.alterado:
            return messagebox.askyesno(
                "Descartar alterações?",
                "Há alterações não salvas. Deseja descartá-las?", parent=self)
        return True

    def _trocar_tela(self, classe, confirmar=True, **opcoes):
        if confirmar and not self._pode_sair():
            return
        if self._moldura is not None:
            # Destruir a moldura remove a tela inteira (inclusive as partes internas
            # das telas com rolagem, que sobravam no CustomTkinter 5.2).
            self._moldura.destroy()
        self._moldura = ctk.CTkFrame(self._conteudo, fg_color="transparent")
        self._moldura.pack(fill="both", expand=True)
        self._tela = classe(self._moldura, self, **opcoes)
        self._tela.pack(fill="both", expand=True)

    def mostrar_inicio(self):
        self._trocar_tela(PainelInicial)

    def mostrar_contatos(self, confirmar=True, **opcoes):
        self._trocar_tela(TelaContatos, confirmar, **opcoes)

    def novo_contato(self):
        self._trocar_tela(Formulario)

    def editar_contato(self, id_contato):
        contato = self.gerenciador.obter(id_contato)
        if contato:
            self._trocar_tela(Formulario, contato=contato)

    def cancelar_formulario(self):
        self.mostrar_contatos()

    # ---------- ações ----------
    def alternar_favorito(self, id_contato):
        favorito = self.gerenciador.alternar_favorito(id_contato)
        self._tela.atualizar()
        self.avisar("Adicionado aos favoritos." if favorito else "Removido dos favoritos.")

    def excluir_contato(self, id_contato):
        contato = self.gerenciador.obter(id_contato)
        if contato and messagebox.askyesno(
                "Confirmar exclusão",
                f"Deseja realmente excluir “{contato.nome}”?\n"
                "Essa ação não pode ser desfeita.", icon="warning", parent=self):
            self.gerenciador.excluir(id_contato)
            self._tela.atualizar()
            messagebox.showinfo("Sucesso", "Contato excluído.", parent=self)

    def copiar(self, texto, descricao):
        self.clipboard_clear()
        self.clipboard_append(texto)
        self.avisar(f"{descricao} copiado para a área de transferência.")

    def exportar(self):
        contatos = self.gerenciador.listar()
        if not contatos:
            messagebox.showinfo("Exportar", "Não há contatos para exportar.", parent=self)
            return
        caminho = filedialog.asksaveasfilename(
            parent=self, title="Exportar contatos", defaultextension=".csv",
            initialfile="contatos.csv", filetypes=[("CSV", "*.csv")])
        if not caminho:
            return
        try:
            total = exportar_csv(contatos, caminho)
        except OSError as erro:
            messagebox.showerror("Erro ao exportar",
                                 f"Não foi possível gravar o arquivo:\n{erro}", parent=self)
            return
        messagebox.showinfo("Sucesso", f"{total} contato(s) exportado(s).", parent=self)

    def importar(self):
        if not self._pode_sair():
            return
        caminho = filedialog.askopenfilename(
            parent=self, title="Importar contatos", filetypes=[("CSV", "*.csv")])
        if not caminho:
            return
        try:
            importados, ignorados = importar_csv(self.gerenciador, caminho)
        except (OSError, ErroValidacao) as erro:
            messagebox.showerror("Erro ao importar", str(erro), parent=self)
            return
        mensagem = f"{importados} contato(s) importado(s)."
        if ignorados:
            mensagem += f"\n{len(ignorados)} linha(s) ignorada(s):\n\n"
            mensagem += "\n".join(ignorados[:8])
            if len(ignorados) > 8:
                mensagem += "\n…"
        messagebox.showinfo("Importação concluída", mensagem, parent=self)
        self.mostrar_contatos(confirmar=False)

    def backup(self):
        nome = f"contatos_backup_{datetime.now():%Y%m%d_%H%M%S}.db"
        caminho = filedialog.asksaveasfilename(
            parent=self, title="Salvar backup", defaultextension=".db",
            initialfile=nome, filetypes=[("Banco SQLite", "*.db")])
        if not caminho:
            return
        self.gerenciador.fazer_backup(caminho)
        messagebox.showinfo("Sucesso", f"Backup salvo em:\n{caminho}", parent=self)

    def avisar(self, mensagem):
        """Mensagem rápida no rodapé, para ações simples."""
        if self._aviso_agendado:
            self.after_cancel(self._aviso_agendado)
        self._aviso.configure(text=mensagem)
        self._aviso_agendado = self.after(3500, lambda: self._aviso.configure(text=""))

    def _trocar_tema(self):
        ctk.set_appearance_mode("dark" if self._tema.get() else "light")
        if isinstance(self._tela, TelaContatos):
            self._tela.aplicar_tema()

    def _fechar(self):
        if self._pode_sair():
            self.destroy()

    def report_callback_exception(self, tipo, erro, rastro):
        """Mostra erros inesperados em vez de falhar em silêncio."""
        if issubclass(tipo, (ErroBancoDados, ErroValidacao)):
            messagebox.showerror("ContactFlow", str(erro), parent=self)
        else:
            super().report_callback_exception(tipo, erro, rastro)
            messagebox.showerror("Erro inesperado", str(erro), parent=self)
