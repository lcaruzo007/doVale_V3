"""
Barra de menu superior (Arquivo, Editar, Analisar, Ajuda) da IDE doVale.
"""

import tkinter as tk
from tkinter import messagebox
from .tema import TEMA


class BarraMenu(tk.Menu):
    def __init__(self, app, **kw):
        super().__init__(app, bg=TEMA["bg_principal"], fg=TEMA["texto"],
                          activebackground=TEMA["btn_hover"], activeforeground=TEMA["texto"],
                          **kw)
        self.app = app
        app.config(menu=self)
        self._construir()

    def _construir(self):
        menu_arquivo = tk.Menu(self, tearoff=0, bg=TEMA["bg_painel"], fg=TEMA["texto"],
                                activebackground=TEMA["btn_hover"], activeforeground=TEMA["texto"])
        menu_arquivo.add_command(label="📂 Abrir...        Ctrl+O", command=self.app.acao_abrir)
        menu_arquivo.add_command(label="💾 Salvar          Ctrl+S", command=self.app.acao_salvar)
        menu_arquivo.add_command(label="💾 Salvar como...", command=self.app.acao_salvar_como)
        menu_arquivo.add_separator()
        menu_arquivo.add_command(label="🚪 Sair", command=self.app.acao_sair)
        self.add_cascade(label="Arquivo", menu=menu_arquivo)

        menu_editar = tk.Menu(self, tearoff=0, bg=TEMA["bg_painel"], fg=TEMA["texto"],
                               activebackground=TEMA["btn_hover"], activeforeground=TEMA["texto"])
        menu_editar.add_command(label="🧹 Limpar tudo     Ctrl+L", command=self.app.acao_limpar)
        self.add_cascade(label="Editar", menu=menu_editar)

        menu_analisar = tk.Menu(self, tearoff=0, bg=TEMA["bg_painel"], fg=TEMA["texto"],
                                 activebackground=TEMA["btn_hover"], activeforeground=TEMA["texto"])
        menu_analisar.add_command(label="✨ Analisar código  Ctrl+F5", command=self.app.acao_analisar)
        self.add_cascade(label="Analisar", menu=menu_analisar)

        menu_ajuda = tk.Menu(self, tearoff=0, bg=TEMA["bg_painel"], fg=TEMA["texto"],
                              activebackground=TEMA["btn_hover"], activeforeground=TEMA["texto"])
        menu_ajuda.add_command(label="Sobre a doVale IDE", command=self._sobre)
        self.add_cascade(label="Ajuda", menu=menu_ajuda)

    def _sobre(self):
        messagebox.showinfo(
            "Sobre",
            "✨ doVale IDE – Linguagem .lgbt\n\n"
            "IDE com editor, análise léxica, sintática e\n"
            "visualização de AST para a linguagem doVale.",
        )
