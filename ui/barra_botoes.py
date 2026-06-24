"""
Barra de botões de ação rápida (Abrir, Salvar, Analisar, Limpar) da IDE doVale.
"""

import tkinter as tk
from .tema import TEMA


class BarraBotoes(tk.Frame):
    def __init__(self, app, **kw):
        super().__init__(app, bg=TEMA["bg_principal"], **kw)
        self.app = app
        self.pack(side="top", fill="x", padx=6, pady=(6, 0))
        self._construir()

    def _botao(self, texto, comando, destaque=False):
        bg = TEMA["btn_analisar"] if destaque else TEMA["btn_bg"]
        fg = TEMA["btn_analisar_fg"] if destaque else TEMA["btn_fg"]
        b = tk.Button(
            self, text=texto, command=comando,
            bg=bg, fg=fg, activebackground=TEMA["btn_hover"], activeforeground=fg,
            font=TEMA["fonte_ui"], relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
        )
        b.pack(side="left", padx=(0, 6))
        return b

    def _construir(self):
        self._botao("📂 Abrir", self.app.acao_abrir)
        self._botao("💾 Salvar", self.app.acao_salvar)
        self._botao("✨ Analisar", self.app.acao_analisar, destaque=True)
        self._botao("🧹 Limpar", self.app.acao_limpar)
