"""
Analisador Léxico da linguagem doVale (.lgbt)
Produz a lista de tokens que serão consumidos pelo analisador sintático.
"""

import re
from dataclasses import dataclass
from typing import Optional

# ─────────────────────────────────────────────
#  Tipos de tokens
# ─────────────────────────────────────────────
TOKEN_TYPES = [
    # Palavras reservadas
    ("INHAI",            r"INHAÍ"),
    ("SAIU",             r"SAIU"),
    ("AVISA",            r"avisa"),
    ("PERGUNTA",         r"pergunta"),
    ("SE",               r"se_for_babadeiro"),
    ("SENAO",            r"senao_mona"),
    ("ENQUANTO",         r"enquanto_tiver_close"),

    # Tipos de variáveis
    ("TIPO_VAR",         r"~armario|~lgbtqiapn|~int|~float|~jura"),

    # Comentários (descartados) — precisa vir ANTES de OPER_MAT,
    # senão "--" é lido como dois operadores de subtração
    ("COMMENT",          r"--.*"),

    # Operadores relacionais — precisa vir ANTES de OPER_ATRIB,
    # senão "==" é lido como dois operadores de atribuição "="
    ("OPER_REL",         r"<=|>=|==|!=|<|>"),

    # Operadores de atribuição (ordem importa: mais longos primeiro)
    ("OPER_ATRIB",       r":=|\$=|=\+|=\*|="),

    # Operadores matemáticos
    ("OPER_MAT",         r"[+\-*/]"),

    # Literais
    ("STRING",           r'"[^"]*"'),
    ("NUM_DECIMAL",      r"[0-9]+\.[0-9]+"),
    ("NUM_INTEIRO",      r"[0-9]+"),

    # Identificadores (devem vir DEPOIS das palavras reservadas)
    ("ID",               r"#[a-zA-Z0-9_]+"),

    # Delimitadores
    ("ABRE_CHAVE",       r"\{"),
    ("FECHA_CHAVE",      r"\}"),
    ("ABRE_PAR",         r"\("),
    ("FECHA_PAR",        r"\)"),
    ("ABRE_COL",         r"\["),
    ("FECHA_COL",        r"\]"),
    ("PONTO",            r"\."),

    # Erros léxicos (detectados por último)
    ("ERR_STRING_MF",    r'"[^"]*$'),
    ("ERR_NUM_MF",       r"[0-9]+\.[a-zA-Z]"),
    ("ERR_ID_MF",        r"#@[^a-zA-Z0-9_]+"),
    ("ERR_CHAR_INVAL",   r"&|\|"),
]

# Padrão mestre
_MASTER = "|".join(f"(?P<{name}>{pattern})" for name, pattern in TOKEN_TYPES)
_REGEX  = re.compile(_MASTER)

# ─────────────────────────────────────────────
#  Dataclass Token
# ─────────────────────────────────────────────
@dataclass
class Token:
    tipo:   str
    lexema: str
    linha:  int
    coluna: int

    def __repr__(self):
        return f"Token({self.tipo!r}, {self.lexema!r}, L{self.linha}:C{self.coluna})"

    @property
    def eh_erro(self):
        return self.tipo.startswith("ERR_")

# ─────────────────────────────────────────────
#  Analisador Léxico
# ─────────────────────────────────────────────
class AnalisadorLexico:
    def __init__(self, codigo: str):
        self.codigo  = codigo
        self.tokens  : list[Token] = []
        self.erros   : list[Token] = []

    def analisar(self) -> list[Token]:
        self.tokens = []
        self.erros  = []

        linhas = self.codigo.split("\n")
        for num_linha, linha in enumerate(linhas, start=1):
            pos = 0
            while pos < len(linha):
                # Pula espaços
                if linha[pos].isspace():
                    pos += 1
                    continue

                m = _REGEX.match(linha, pos)
                if not m:
                    # Caractere inesperado
                    tok = Token("ERR_CHAR_INVAL", linha[pos], num_linha, pos + 1)
                    self.erros.append(tok)
                    self.tokens.append(tok)
                    pos += 1
                    continue

                tipo   = m.lastgroup
                lexema = m.group()
                coluna = pos + 1

                tok = Token(tipo, lexema, num_linha, coluna)

                if tipo == "COMMENT":
                    pos = len(linha)   # descarta resto da linha
                    continue

                if tok.eh_erro:
                    self.erros.append(tok)

                self.tokens.append(tok)
                pos = m.end()

        return self.tokens