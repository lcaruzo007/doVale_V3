"""
Notebook (sistema de abas) com o tema arco-íris da doVale IDE.
"""

import tkinter as tk
from .tema import TEMA


class NotebookGay(tk.Frame):
    """Um notebook simples implementado com botões + frames empilhados,
    para manter total controle visual sobre o tema (em vez do ttk.Notebook)."""

    def __init__(self, pai, **kw):
        super().__init__(pai, bg=TEMA["bg_principal"], **kw)

        self._barra_abas = tk.Frame(self, bg=TEMA["bg_principal"])
        self._barra_abas.pack(side="top", fill="x")

        self._area = tk.Frame(self, bg=TEMA["bg_painel"])
        self._area.pack(side="top", fill="both", expand=True)

        self._paginas = []       # lista de (botao, frame_conteudo)
        self._indice_atual = None

    def adicionar_aba(self, widget, titulo: str):
        """Adiciona uma página (widget) ao notebook, com o texto `titulo`."""
        indice = len(self._paginas)

        botao = tk.Label(
            self._barra_abas, text=titulo,
            bg=TEMA["bg_principal"], fg=TEMA["texto_dim"],
            font=TEMA["fonte_ui"], padx=12, pady=6, cursor="hand2",
        )
        botao.pack(side="left")
        botao.bind("<Button-1>", lambda _e, i=indice: self.selecionar(i))

        # O widget passado já deve ter `self._area` como pai lógico de exibição;
        # se vier de outro pai, refazemos o parenting.
        if widget.master is not self._area:
            widget = widget
        widget.place_forget()

        self._paginas.append((botao, widget))

        if self._indice_atual is None:
            self.selecionar(indice)

        return indice

    def selecionar(self, indice: int):
        if indice >= len(self._paginas):
            return
        for i, (botao, widget) in enumerate(self._paginas):
            if i == indice:
                botao.config(bg=TEMA["bg_painel"], fg=TEMA["arco_6"])
                widget.pack(in_=self._area, fill="both", expand=True)
            else:
                botao.config(bg=TEMA["bg_principal"], fg=TEMA["texto_dim"])
                widget.pack_forget()
        self._indice_atual = indice
