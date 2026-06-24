"""
Painel que exibe a lista de tokens gerados pelo analisador léxico.
"""

import tkinter as tk
from tkinter import scrolledtext
from .tema import TEMA


class PainelTokens(tk.Frame):
    def __init__(self, pai, **kw):
        super().__init__(pai, bg=TEMA["bg_painel"], **kw)
        self._construir()

    def _construir(self):
        self.texto = scrolledtext.ScrolledText(
            self, wrap="none", bg=TEMA["bg_editor"], fg=TEMA["texto"],
            insertbackground=TEMA["cursor"], font=TEMA["fonte_mono"],
            relief="flat", bd=0, padx=8, pady=6, state="disabled",
        )
        self.texto.pack(fill="both", expand=True, padx=4, pady=4)

        self.texto.tag_config("cabecalho", foreground=TEMA["arco_6"])
        self.texto.tag_config("token", foreground=TEMA["sin_id"])
        self.texto.tag_config("erro", foreground=TEMA["texto_erro"])
        self.texto.tag_config("ok", foreground=TEMA["texto_ok"])

    def exibir(self, tokens, erros=None):
        erros = erros or []
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")

        self.texto.insert("end", f"🏷️  {len(tokens)} token(s) encontrado(s)\n\n", "cabecalho")

        for tok in tokens:
            tag = "erro" if getattr(tok, "eh_erro", False) else "token"
            self.texto.insert(
                "end",
                f"L{tok.linha:>3}:C{tok.coluna:<3}  {tok.tipo:<16}  {tok.lexema!r}\n",
                tag,
            )

        if not erros:
            self.texto.insert("end", "\n✅ Nenhum erro léxico encontrado!\n", "ok")
        else:
            self.texto.insert("end", f"\n🚨 {len(erros)} erro(s) léxico(s)\n", "erro")

        self.texto.config(state="disabled")

    def limpar(self):
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.config(state="disabled")
