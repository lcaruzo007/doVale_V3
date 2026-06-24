"""
Analisador Sintático (Parser) da linguagem doVale (.lgbt)

Gramática (notação EBNF simplificada):
─────────────────────────────────────────────────────────
programa        → INHAÍ "." instrucao* SAIU "."
instrucao       → decl_var | atribuicao | cmd_avisa | cmd_pergunta
                | cmd_se | cmd_enquanto
decl_var        → TIPO_VAR ID (OPER_ATRIB expressao)? "."
atribuicao      → ID OPER_ATRIB expressao "."
cmd_avisa       → "avisa" "(" expressao ")" "."
cmd_pergunta    → "pergunta" "(" ID ")" "."
cmd_se          → "se_for_babadeiro" "(" expressao ")" "{" instrucao* "}"
                  ("senao_mona" "{" instrucao* "}")? "."
cmd_enquanto    → "enquanto_tiver_close" "(" expressao ")" "{" instrucao* "}" "."
expressao       → comparacao
comparacao      → aditiva (OPER_REL aditiva)?
aditiva         → multiplicativa (("+"|"-") multiplicativa)*
multiplicativa  → primaria (("*"|"/") primaria)*
primaria        → ID acesso_vetor? | NUM_INTEIRO | NUM_DECIMAL | STRING | "(" expressao ")"
acesso_vetor    → "[" expressao "]"
─────────────────────────────────────────────────────────
"""

from .lexico  import Token
from .ast_nos import (
    Programa, DeclaracaoVar, Atribuicao, Avisa, Pergunta,
    Se, Enquanto, ExpBinaria, Literal, Variavel, AcessoVetor,
)


class ErroSintatico(Exception):
    def __init__(self, mensagem: str, linha: int, coluna: int):
        super().__init__(mensagem)
        self.linha   = linha
        self.coluna  = coluna
        self.msg_curta = mensagem

    def __str__(self):
        return f"[L{self.linha}:C{self.coluna}] {self.msg_curta}"


class AnalisadorSintatico:
    def __init__(self, tokens: list[Token]):
        # Remove tokens de erro léxico antes de parsear (eles já foram reportados)
        self.tokens  = [t for t in tokens if not t.eh_erro]
        self.pos     = 0
        self.erros   : list[ErroSintatico] = []
        self.ast     : Programa | None = None

    # ─────────────────────────────────────────
    #  Utilitários de navegação
    # ─────────────────────────────────────────

    def _atual(self) -> Token | None:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def _proximo(self) -> Token | None:
        if self.pos + 1 < len(self.tokens):
            return self.tokens[self.pos + 1]
        return None

    def _consume(self, tipo: str, lexema: str | None = None) -> Token:
        tok = self._atual()
        if tok is None:
            raise ErroSintatico(
                f"Fim inesperado do arquivo; esperava {tipo!r}",
                0, 0
            )
        if tok.tipo != tipo or (lexema and tok.lexema != lexema):
            esperado = f"{tipo!r}" + (f" ({lexema!r})" if lexema else "")
            raise ErroSintatico(
                f"Esperava {esperado}, encontrei {tok.tipo!r} ({tok.lexema!r})",
                tok.linha, tok.coluna
            )
        self.pos += 1
        return tok

    def _verifica(self, *tipos) -> bool:
        tok = self._atual()
        return tok is not None and tok.tipo in tipos

    def _verifica_lexema(self, *lexemas) -> bool:
        tok = self._atual()
        return tok is not None and tok.lexema in lexemas

    def _registra_erro(self, e: ErroSintatico):
        self.erros.append(e)

    def _recupera(self):
        """Pula tokens até encontrar um ponto (sincronização de erro)."""
        while self._atual() and self._atual().tipo != "PONTO":
            self.pos += 1
        if self._atual() and self._atual().tipo == "PONTO":
            self.pos += 1   # consome o ponto

    # ─────────────────────────────────────────
    #  Entrada principal
    # ─────────────────────────────────────────

    def analisar(self) -> Programa:
        self.erros = []
        self.pos   = 0

        try:
            prog = self._programa()
        except ErroSintatico as e:
            self._registra_erro(e)
            prog = Programa(corpo=[])

        self.ast = prog
        return prog

    # ─────────────────────────────────────────
    #  Regras gramaticais
    # ─────────────────────────────────────────

    def _programa(self) -> Programa:
        tok = self._atual()
        if tok is None or tok.tipo != "INHAI":
            raise ErroSintatico("Programa deve começar com 'INHAÍ'", 1, 1)
        self._consume("INHAI")
        self._consume("PONTO")

        corpo = []
        while self._atual() and self._atual().tipo != "SAIU":
            try:
                inst = self._instrucao()
                if inst:
                    corpo.append(inst)
            except ErroSintatico as e:
                self._registra_erro(e)
                self._recupera()

        if not self._atual():
            raise ErroSintatico("Programa sem 'SAIU' no final", 0, 0)

        self._consume("SAIU")
        # SAIU não exige ponto segundo os exemplos — mas aceita
        if self._atual() and self._atual().tipo == "PONTO":
            self._consume("PONTO")

        return Programa(corpo=corpo)

    def _instrucao(self):
        tok = self._atual()
        if tok is None:
            return None

        if tok.tipo == "TIPO_VAR":
            return self._decl_var()
        if tok.tipo == "ID":
            return self._atribuicao()
        if tok.tipo == "AVISA":
            return self._cmd_avisa()
        if tok.tipo == "PERGUNTA":
            return self._cmd_pergunta()
        if tok.tipo == "SE":
            return self._cmd_se()
        if tok.tipo == "ENQUANTO":
            return self._cmd_enquanto()

        raise ErroSintatico(
            f"Instrução inesperada: {tok.tipo!r} ({tok.lexema!r})",
            tok.linha, tok.coluna
        )

    # ── Declaração de variável ──
    def _decl_var(self) -> DeclaracaoVar:
        tok_tipo = self._consume("TIPO_VAR")
        tok_id   = self._consume("ID")
        linha    = tok_tipo.linha

        valor = None
        if self._verifica("OPER_ATRIB"):
            self._consume("OPER_ATRIB")
            valor = self._expressao()

        self._consume("PONTO")
        return DeclaracaoVar(tipo_var=tok_tipo.lexema, nome=tok_id.lexema,
                             valor=valor, linha=linha)

    # ── Atribuição ──
    def _atribuicao(self) -> Atribuicao:
        tok_id = self._consume("ID")
        tok_op = self._consume("OPER_ATRIB")
        valor  = self._expressao()
        self._consume("PONTO")
        return Atribuicao(nome=tok_id.lexema, operador=tok_op.lexema,
                          valor=valor, linha=tok_id.linha)

    # ── avisa ──
    def _cmd_avisa(self) -> Avisa:
        tok = self._consume("AVISA")
        self._consume("ABRE_PAR")
        expr = self._expressao()
        self._consume("FECHA_PAR")
        self._consume("PONTO")
        return Avisa(expressao=expr, linha=tok.linha)

    # ── pergunta ──
    def _cmd_pergunta(self) -> Pergunta:
        tok = self._consume("PERGUNTA")
        self._consume("ABRE_PAR")
        tok_id = self._consume("ID")
        self._consume("FECHA_PAR")
        self._consume("PONTO")
        return Pergunta(variavel=tok_id.lexema, linha=tok.linha)

    # ── se_for_babadeiro ──
    def _cmd_se(self) -> Se:
        tok = self._consume("SE")
        linha = tok.linha

        self._consume("ABRE_PAR")
        cond = self._expressao()
        self._consume("FECHA_PAR")
        self._consume("ABRE_CHAVE")

        entao = []
        while self._atual() and self._atual().tipo != "FECHA_CHAVE":
            try:
                inst = self._instrucao()
                if inst:
                    entao.append(inst)
            except ErroSintatico as e:
                self._registra_erro(e)
                self._recupera()

        self._consume("FECHA_CHAVE")

        senao = []
        if self._verifica("SENAO"):
            self._consume("SENAO")
            self._consume("ABRE_CHAVE")
            while self._atual() and self._atual().tipo != "FECHA_CHAVE":
                try:
                    inst = self._instrucao()
                    if inst:
                        senao.append(inst)
                except ErroSintatico as e:
                    self._registra_erro(e)
                    self._recupera()
            self._consume("FECHA_CHAVE")

        self._consume("PONTO")
        return Se(condicao=cond, entao=entao, senao=senao, linha=linha)

    # ── enquanto_tiver_close ──
    def _cmd_enquanto(self) -> Enquanto:
        tok = self._consume("ENQUANTO")
        linha = tok.linha

        self._consume("ABRE_PAR")
        cond = self._expressao()
        self._consume("FECHA_PAR")
        self._consume("ABRE_CHAVE")

        corpo = []
        while self._atual() and self._atual().tipo != "FECHA_CHAVE":
            try:
                inst = self._instrucao()
                if inst:
                    corpo.append(inst)
            except ErroSintatico as e:
                self._registra_erro(e)
                self._recupera()

        self._consume("FECHA_CHAVE")
        self._consume("PONTO")
        return Enquanto(condicao=cond, corpo=corpo, linha=linha)

    # ─────────────────────────────────────────
    #  Expressões
    # ─────────────────────────────────────────

    def _expressao(self):
        return self._comparacao()

    def _comparacao(self):
        esq = self._aditiva()
        if self._verifica("OPER_REL"):
            op  = self._consume("OPER_REL")
            dir = self._aditiva()
            return ExpBinaria(esquerda=esq, operador=op.lexema, direita=dir)
        return esq

    def _aditiva(self):
        esq = self._multiplicativa()
        while self._verifica("OPER_MAT") and self._atual().lexema in ("+", "-"):
            op  = self._consume("OPER_MAT")
            dir = self._multiplicativa()
            esq = ExpBinaria(esquerda=esq, operador=op.lexema, direita=dir)
        return esq

    def _multiplicativa(self):
        esq = self._primaria()
        while self._verifica("OPER_MAT") and self._atual().lexema in ("*", "/"):
            op  = self._consume("OPER_MAT")
            dir = self._primaria()
            esq = ExpBinaria(esquerda=esq, operador=op.lexema, direita=dir)
        return esq

    def _primaria(self):
        tok = self._atual()
        if tok is None:
            raise ErroSintatico("Expressão incompleta", 0, 0)

        if tok.tipo == "NUM_INTEIRO":
            self.pos += 1
            return Literal(valor=int(tok.lexema), tipo="inteiro")

        if tok.tipo == "NUM_DECIMAL":
            self.pos += 1
            return Literal(valor=float(tok.lexema), tipo="decimal")

        if tok.tipo == "STRING":
            self.pos += 1
            return Literal(valor=tok.lexema[1:-1], tipo="string")

        if tok.tipo == "ID":
            self.pos += 1
            # Verifica acesso a vetor
            if self._verifica("ABRE_COL"):
                self._consume("ABRE_COL")
                idx = self._expressao()
                self._consume("FECHA_COL")
                return AcessoVetor(nome=tok.lexema, indice=idx, linha=tok.linha)
            return Variavel(nome=tok.lexema, linha=tok.linha)

        if tok.tipo == "ABRE_PAR":
            self._consume("ABRE_PAR")
            expr = self._expressao()
            self._consume("FECHA_PAR")
            return expr

        raise ErroSintatico(
            f"Expressão inválida: {tok.tipo!r} ({tok.lexema!r})",
            tok.linha, tok.coluna
        )