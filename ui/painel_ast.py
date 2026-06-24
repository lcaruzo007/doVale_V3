"""
Painel que exibe a Árvore Sintática Abstrata (AST) formatada.
"""

import tkinter as tk
from tkinter import scrolledtext
from .tema import TEMA


class PainelAST(tk.Frame):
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
        self.texto.tag_config("erro", foreground=TEMA["texto_erro"])

    def exibir(self, ast, erros=None):
        erros = erros or []
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")

        if ast is not None:
            from src.ast_formatador import formatar_ast
            self.texto.insert("end", "🌳 ÁRVORE SINTÁTICA\n\n", "cabecalho")
            self.texto.insert("end", formatar_ast(ast))
        else:
            self.texto.insert("end", "⚠️  Não foi possível montar a árvore sintática.\n", "erro")

        if erros:
            self.texto.insert("end", f"\n\n🚨 {len(erros)} erro(s) sintático(s):\n", "erro")
            for e in erros:
                self.texto.insert("end", f"  • {e}\n", "erro")

        self.texto.config(state="disabled")

    def limpar(self):
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.config(state="disabled")
