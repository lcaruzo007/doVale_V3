"""
Widget de edição de código com realce de sintaxe para a linguagem doVale.
"""

import tkinter as tk
from tkinter import scrolledtext
from .tema import TEMA

# Palavras-chave por categoria (para highlight)
_KW_RESERVADAS  = {"INHAÍ", "SAIU"}
_KW_CONTROLE    = {"se_for_babadeiro", "senao_mona", "enquanto_tiver_close"}
_KW_IO          = {"avisa", "pergunta"}
_KW_TIPOS       = {"~armario", "~lgbtqiapn", "~int", "~float", "~jura"}


class EditorCodigo(tk.Frame):
    def __init__(self, pai, on_change=None, **kw):
        super().__init__(pai, bg=TEMA["bg_principal"], **kw)
        self._on_change = on_change
        self._highlight_pendente = False
        self._construir()

    def _construir(self):
        # Números de linha
        self._nums = tk.Text(
            self, width=4, state="disabled",
            bg=TEMA["bg_linha"], fg=TEMA["texto_dim"],
            font=TEMA["fonte_editor"], relief="flat",
            bd=0, cursor="arrow", selectbackground=TEMA["bg_linha"],
        )
        self._nums.pack(side="left", fill="y")

        # Scrollbar vertical (compartilhada)
        vsb = tk.Scrollbar(self, orient="vertical", bg=TEMA["bg_painel"])
        vsb.pack(side="right", fill="y")

        # Área de texto principal
        self.text = tk.Text(
            self, undo=True, wrap="none",
            bg=TEMA["bg_editor"], fg=TEMA["texto"],
            insertbackground=TEMA["cursor"],
            selectbackground=TEMA["sel_bg"],
            font=TEMA["fonte_editor"],
            relief="flat", bd=0, padx=8, pady=4,
            yscrollcommand=lambda *a: (vsb.set(*a), self._sincronizar_nums()),
            tabs="4",
        )
        self.text.pack(side="left", fill="both", expand=True)
        vsb.config(command=self.text.yview)

        # Tags de highlight
        self.text.tag_config("kw_res",   foreground=TEMA["sin_kw"],     font=(TEMA["fonte_editor"][0], TEMA["fonte_editor"][1], "bold"))
        self.text.tag_config("kw_ctrl",  foreground=TEMA["arco_7"],     font=(TEMA["fonte_editor"][0], TEMA["fonte_editor"][1], "bold"))
        self.text.tag_config("kw_io",    foreground=TEMA["arco_4"])
        self.text.tag_config("kw_tipo",  foreground=TEMA["sin_tipo"])
        self.text.tag_config("id_tag",   foreground=TEMA["sin_id"])
        self.text.tag_config("string",   foreground=TEMA["sin_string"])
        self.text.tag_config("numero",   foreground=TEMA["sin_num"])
        self.text.tag_config("comment",  foreground=TEMA["sin_comment"])
        self.text.tag_config("operador", foreground=TEMA["sin_op"])
        self.text.tag_config("erro",     underline=True, foreground=TEMA["texto_erro"])

        # Eventos
        self.text.bind("<<Modified>>", self._ao_modificar)
        self.text.bind("<Configure>", lambda _: self._sincronizar_nums())

    def _ao_modificar(self, _=None):
        if not self.text.edit_modified():
            return
        self.text.edit_modified(False)
        if self._on_change:
            self._on_change()
        self._agendar_highlight()
        self._sincronizar_nums()

    def _agendar_highlight(self):
        if not self._highlight_pendente:
            self._highlight_pendente = True
            self.after(80, self._aplicar_highlight)

    def _aplicar_highlight(self):
        self._highlight_pendente = False
        codigo = self.text.get("1.0", "end-1c")

        # Remove tags anteriores
        for tag in ("kw_res", "kw_ctrl", "kw_io", "kw_tipo",
                    "id_tag", "string", "numero", "comment", "operador"):
            self.text.tag_remove(tag, "1.0", "end")

        import re
        padroes = [
            ("comment",  r"--.*"),
            ("string",   r'"[^"]*"'),
            ("kw_res",   r"\b(INHAÍ|SAIU)\b"),
            ("kw_ctrl",  r"\b(se_for_babadeiro|senao_mona|enquanto_tiver_close)\b"),
            ("kw_io",    r"\b(avisa|pergunta)\b"),
            ("kw_tipo",  r"~(armario|lgbtqiapn|int|float|jura)\b"),
            ("id_tag",   r"#[a-zA-Z0-9_]+"),
            ("numero",   r"\b[0-9]+(?:\.[0-9]+)?\b"),
            ("operador", r":=|\$=|=\+|=\*|<=|>=|==|!=|[=<>+\-*/]"),
        ]
        for tag, padrao in padroes:
            for m in re.finditer(padrao, codigo):
                ini = self._idx(codigo, m.start())
                fim = self._idx(codigo, m.end())
                self.text.tag_add(tag, ini, fim)

    def _idx(self, codigo: str, char_pos: int) -> str:
        """Converte posição absoluta em índice tkinter linha.col."""
        sub  = codigo[:char_pos]
        lin  = sub.count("\n") + 1
        col  = len(sub) - sub.rfind("\n") - 1
        return f"{lin}.{col}"

    def _sincronizar_nums(self):
        self._nums.config(state="normal")
        self._nums.delete("1.0", "end")
        linhas = int(self.text.index("end-1c").split(".")[0])
        self._nums.insert("1.0", "\n".join(str(i) for i in range(1, linhas + 1)))
        self._nums.config(state="disabled")

    # ─── API pública ───

    def obter_codigo(self) -> str:
        return self.text.get("1.0", "end-1c")

    def inserir_codigo(self, codigo: str):
        self.text.delete("1.0", "end")
        self.text.insert("1.0", codigo)
        self._aplicar_highlight()
        self._sincronizar_nums()

    def limpar(self):
        self.text.delete("1.0", "end")
        self._sincronizar_nums()