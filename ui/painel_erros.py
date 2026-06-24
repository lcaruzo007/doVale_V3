"""
Painel que consolida e exibe todos os erros (léxicos + sintáticos).
"""

import tkinter as tk
from tkinter import scrolledtext
from .tema import TEMA


class PainelErros(tk.Frame):
    def __init__(self, pai, **kw):
        super().__init__(pai, bg=TEMA["bg_painel"], **kw)
        self._construir()

    def _construir(self):
        self.texto = scrolledtext.ScrolledText(
            self, wrap="word", bg=TEMA["bg_editor"], fg=TEMA["texto"],
            insertbackground=TEMA["cursor"], font=TEMA["fonte_mono"],
            relief="flat", bd=0, padx=8, pady=6, state="disabled",
        )
        self.texto.pack(fill="both", expand=True, padx=4, pady=4)

        self.texto.tag_config("cabecalho", foreground=TEMA["arco_6"])
        self.texto.tag_config("erro_lex", foreground=TEMA["texto_erro"])
        self.texto.tag_config("erro_sin", foreground=TEMA["arco_2"])
        self.texto.tag_config("ok", foreground=TEMA["texto_ok"])

    def exibir(self, erros_lexicos, erros_sintaticos):
        erros_lexicos = erros_lexicos or []
        erros_sintaticos = erros_sintaticos or []

        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")

        total = len(erros_lexicos) + len(erros_sintaticos)

        if total == 0:
            self.texto.insert("end", "✅ Nenhum erro encontrado, mona! Tudo certinho ; )\n", "ok")
            self.texto.config(state="disabled")
            return

        if erros_lexicos:
            self.texto.insert("end", f"🚨 ERROS LÉXICOS ({len(erros_lexicos)})\n\n", "cabecalho")
            for tok in erros_lexicos:
                self.texto.insert(
                    "end",
                    f"  • L{tok.linha}:C{tok.coluna}  →  {tok.tipo}  ({tok.lexema!r})\n",
                    "erro_lex",
                )
            self.texto.insert("end", "\n")

        if erros_sintaticos:
            self.texto.insert("end", f"🚨 ERROS SINTÁTICOS ({len(erros_sintaticos)})\n\n", "cabecalho")
            for e in erros_sintaticos:
                self.texto.insert("end", f"  • {e}\n", "erro_sin")

        self.texto.config(state="disabled")

    def limpar(self):
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.config(state="disabled")
