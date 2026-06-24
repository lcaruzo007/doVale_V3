"""
Interface Gráfica da IDE doVale – tema arco-íris LGBTQIA+ 
Arquivo principal – execute com:  python main.py
"""

import tkinter as tk
from tkinter import filedialog, messagebox, font
import sys
import os

# Garante que o diretório raiz está no path
sys.path.insert(0, os.path.dirname(__file__))

from src import AnalisadorLexico, AnalisadorSintatico, formatar_ast
from ui.editor      import EditorCodigo
from ui.painel_tokens import PainelTokens
from ui.painel_ast   import PainelAST
from ui.painel_erros import PainelErros
from ui.barra_menu   import BarraMenu
from ui.barra_botoes import BarraBotoes
from ui.tema         import TEMA


class AppDoVale(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("✨ doVale IDE – Linguagem .lgbt")
        self.geometry("1300x800")
        self.minsize(900, 600)
        self.configure(bg=TEMA["bg_principal"])

        # Estado
        self.arquivo_atual: str | None = None
        self.modificado = False

        # ── Construção da UI ──
        BarraMenu(self)
        BarraBotoes(self)
        self._montar_paineis()
        self._atalhos()

        # Exemplo inicial
        self.editor.inserir_codigo(_EXEMPLO_INICIAL)

    # ─────────────────────────────────────────
    #  Layout
    # ─────────────────────────────────────────

    def _montar_paineis(self):
        # Container principal
        main = tk.PanedWindow(self, orient=tk.HORIZONTAL,
                              bg=TEMA["bg_principal"], sashwidth=6,
                              sashrelief="flat", sashpad=2)
        main.pack(fill="both", expand=True, padx=6, pady=(0, 6))

        # ── Painel esquerdo: editor ──
        frame_esq = tk.Frame(main, bg=TEMA["bg_principal"])
        tk.Label(frame_esq, text="📝  CÓDIGO .lgbt",
                 bg=TEMA["bg_principal"], fg=TEMA["arco_6"],
                 font=TEMA["fonte_titulo"]).pack(anchor="w", padx=4, pady=(4, 0))
        self.editor = EditorCodigo(frame_esq, on_change=self._marcar_modificado)
        self.editor.pack(fill="both", expand=True, padx=4, pady=4)
        main.add(frame_esq, minsize=380)

        # ── Painel direito: resultados ──
        frame_dir = tk.Frame(main, bg=TEMA["bg_principal"])
        notebook = self._notebook_resultados(frame_dir)
        notebook.pack(fill="both", expand=True, padx=4, pady=4)
        main.add(frame_dir, minsize=380)

    def _notebook_resultados(self, pai):
        from ui.notebook_gay import NotebookGay
        nb = NotebookGay(pai)

        self.painel_tokens = PainelTokens(nb)
        self.painel_ast    = PainelAST(nb)
        self.painel_erros  = PainelErros(nb)

        nb.adicionar_aba(self.painel_tokens, "🏷️  Tokens")
        nb.adicionar_aba(self.painel_ast,    "🌳  Árvore Sintática")
        nb.adicionar_aba(self.painel_erros,  "🚨  Erros")

        return nb

    # ─────────────────────────────────────────
    #  Ações
    # ─────────────────────────────────────────

    def acao_abrir(self):
        path = filedialog.askopenfilename(
            title="Abrir arquivo .lgbt",
            filetypes=[("Arquivos doVale", "*.lgbt"), ("Todos", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                codigo = f.read()
            self.editor.limpar()
            self.editor.inserir_codigo(codigo)
            self.arquivo_atual = path
            self.modificado    = False
            self.title(f"✨ doVale IDE – {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Erro ao abrir", str(e))

    def acao_salvar(self):
        if not self.arquivo_atual:
            self.acao_salvar_como()
            return
        try:
            with open(self.arquivo_atual, "w", encoding="utf-8") as f:
                f.write(self.editor.obter_codigo())
            self.modificado = False
            self.title(f"✨ doVale IDE – {os.path.basename(self.arquivo_atual)}")
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))

    def acao_salvar_como(self):
        path = filedialog.asksaveasfilename(
            title="Salvar como",
            defaultextension=".lgbt",
            filetypes=[("Arquivos doVale", "*.lgbt"), ("Todos", "*.*")]
        )
        if not path:
            return
        self.arquivo_atual = path
        self.acao_salvar()

    def acao_analisar(self):
        codigo = self.editor.obter_codigo().strip()
        if not codigo:
            messagebox.showwarning("Ops!", "Nada pra analisar, bixa! Escreve algo primeiro.")
            return

        # 1. Léxico
        lexico = AnalisadorLexico(codigo)
        tokens = lexico.analisar()

        # 2. Sintático
        sintatico = AnalisadorSintatico(tokens)
        ast       = sintatico.analisar()

        # 3. Atualiza painéis
        self.painel_tokens.exibir(tokens, lexico.erros)
        self.painel_ast.exibir(ast, sintatico.erros)
        self.painel_erros.exibir(lexico.erros, sintatico.erros)

        # 4. Feedback na barra de título
        total_erros = len(lexico.erros) + len(sintatico.erros)
        if total_erros == 0:
            self.title("✅ doVale IDE – Análise OK!")
        else:
            self.title(f"❌ doVale IDE – {total_erros} erro(s)")

    def acao_limpar(self):
        if self.modificado:
            ok = messagebox.askyesno("Limpar?", "Tem certeza que quer limpar tudo, mona?")
            if not ok:
                return
        self.editor.limpar()
        self.painel_tokens.limpar()
        self.painel_ast.limpar()
        self.painel_erros.limpar()
        self.arquivo_atual = None
        self.modificado    = False
        self.title("✨ doVale IDE – Linguagem .lgbt")

    def acao_sair(self):
        if self.modificado:
            ok = messagebox.askyesno("Sair?", "Tem alterações não salvas. Sai mesmo, more?")
            if not ok:
                return
        self.destroy()

    def _marcar_modificado(self):
        if not self.modificado:
            self.modificado = True
            titulo = self.title()
            if not titulo.endswith(" *"):
                self.title(titulo + " *")

    def _atalhos(self):
        self.bind("<Control-o>", lambda _: self.acao_abrir())
        self.bind("<Control-s>", lambda _: self.acao_salvar())
        self.bind("<Control-F5>", lambda _: self.acao_analisar())
        self.bind("<Control-l>", lambda _: self.acao_limpar())


# ─────────────────────────────────────────────
#  Código de exemplo inicial
# ─────────────────────────────────────────────

_EXEMPLO_INICIAL = """\
INHAÍ.
-- Exemplo básico da linguagem doVale 
~lgbtqiapn #nome_artista := "Pabllo".

se_for_babadeiro (#nome_artista == "Pabllo") {
    avisa ("YUKAAA!").
}
senao_mona {
    avisa ("Gira a roleta!").
}.

~int #n1 = 10.
~int #n2 = 5.
~int #resultado = 0.
#resultado = #n1 + #n2.
avisa (#resultado).
SAIU.
"""


if __name__ == "__main__":
    app = AppDoVale()
    app.mainloop()