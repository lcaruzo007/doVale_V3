"""
Nós da Árvore Sintática Abstrata (AST) da linguagem doVale.
Cada nó representa uma construção da gramática.
"""

from dataclasses import dataclass, field
from typing import Any, Optional


class No:
    """Base de todos os nós da AST."""
    def aceitar(self, visitante):
        return visitante.visitar(self)

    def para_dict(self) -> dict:
        raise NotImplementedError


# ─────────────────────────────────────────────
#  Nós terminais / estruturais
# ─────────────────────────────────────────────

@dataclass
class Programa(No):
    corpo: list = field(default_factory=list)   # lista de NoInstrucao

    def para_dict(self):
        return {"tipo": "Programa", "corpo": [n.para_dict() for n in self.corpo]}


@dataclass
class DeclaracaoVar(No):
    tipo_var: str
    nome:     str
    valor:    Optional[Any] = None   # pode ser Expressao ou None
    linha:    int = 0

    def para_dict(self):
        return {
            "tipo":    "DeclaracaoVar",
            "tipo_var": self.tipo_var,
            "nome":    self.nome,
            "valor":   self.valor.para_dict() if self.valor else None,
            "linha":   self.linha,
        }


@dataclass
class Atribuicao(No):
    nome:    str
    operador: str
    valor:   Any   # Expressao
    linha:   int = 0

    def para_dict(self):
        return {
            "tipo":     "Atribuicao",
            "nome":     self.nome,
            "operador": self.operador,
            "valor":    self.valor.para_dict(),
            "linha":    self.linha,
        }


@dataclass
class Avisa(No):
    expressao: Any
    linha:     int = 0

    def para_dict(self):
        return {"tipo": "Avisa", "expressao": self.expressao.para_dict(), "linha": self.linha}


@dataclass
class Pergunta(No):
    variavel: str
    linha:    int = 0

    def para_dict(self):
        return {"tipo": "Pergunta", "variavel": self.variavel, "linha": self.linha}


@dataclass
class Se(No):
    condicao:  Any
    entao:     list = field(default_factory=list)
    senao:     list = field(default_factory=list)
    linha:     int  = 0

    def para_dict(self):
        return {
            "tipo":      "Se",
            "condicao":  self.condicao.para_dict(),
            "entao":     [n.para_dict() for n in self.entao],
            "senao":     [n.para_dict() for n in self.senao],
            "linha":     self.linha,
        }


@dataclass
class Enquanto(No):
    condicao: Any
    corpo:    list = field(default_factory=list)
    linha:    int  = 0

    def para_dict(self):
        return {
            "tipo":     "Enquanto",
            "condicao": self.condicao.para_dict(),
            "corpo":    [n.para_dict() for n in self.corpo],
            "linha":    self.linha,
        }


# ─────────────────────────────────────────────
#  Expressões
# ─────────────────────────────────────────────

@dataclass
class ExpBinaria(No):
    esquerda: Any
    operador: str
    direita:  Any

    def para_dict(self):
        return {
            "tipo":     "ExpBinaria",
            "esquerda": self.esquerda.para_dict(),
            "operador": self.operador,
            "direita":  self.direita.para_dict(),
        }


@dataclass
class Literal(No):
    valor: Any
    tipo:  str   # "inteiro" | "decimal" | "string" | "booleano"

    def para_dict(self):
        return {"tipo": "Literal", "subtipo": self.tipo, "valor": self.valor}


@dataclass
class Variavel(No):
    nome:  str
    linha: int = 0

    def para_dict(self):
        return {"tipo": "Variavel", "nome": self.nome, "linha": self.linha}


@dataclass
class AcessoVetor(No):
    nome:  str
    indice: Any
    linha:  int = 0

    def para_dict(self):
        return {
            "tipo":   "AcessoVetor",
            "nome":   self.nome,
            "indice": self.indice.para_dict(),
            "linha":  self.linha,
        }