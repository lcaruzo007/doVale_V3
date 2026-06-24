"""
Formatador da AST – converte a árvore sintática em texto indentado legível.
"""

from .ast_nos import (
    Programa, DeclaracaoVar, Atribuicao, Avisa, Pergunta,
    Se, Enquanto, ExpBinaria, Literal, Variavel, AcessoVetor,
)


def formatar_ast(no, nivel: int = 0) -> str:
    recuo = "  " * nivel
    recuo1 = "  " * (nivel + 1)

    if isinstance(no, Programa):
        linhas = [f"{recuo}📝 PROGRAMA"]
        for inst in no.corpo:
            linhas.append(formatar_ast(inst, nivel + 1))
        return "\n".join(linhas)

    if isinstance(no, DeclaracaoVar):
        val = f"\n{formatar_ast(no.valor, nivel+2)}" if no.valor else " (sem valor)"
        return (f"{recuo}📦 DECLARAÇÃO [{no.tipo_var}] {no.nome} (L{no.linha})"
                + val)

    if isinstance(no, Atribuicao):
        return (f"{recuo}✏️  ATRIBUIÇÃO {no.nome} {no.operador} (L{no.linha})\n"
                f"{formatar_ast(no.valor, nivel+2)}")

    if isinstance(no, Avisa):
        return (f"{recuo}📢 AVISA (L{no.linha})\n"
                f"{formatar_ast(no.expressao, nivel+2)}")

    if isinstance(no, Pergunta):
        return f"{recuo}❓ PERGUNTA → {no.variavel} (L{no.linha})"

    if isinstance(no, Se):
        linhas = [f"{recuo}💅 SE_FOR_BABADEIRO (L{no.linha})"]
        linhas.append(f"{recuo1}CONDIÇÃO:")
        linhas.append(formatar_ast(no.condicao, nivel + 2))
        linhas.append(f"{recuo1}ENTÃO:")
        for inst in no.entao:
            linhas.append(formatar_ast(inst, nivel + 2))
        if no.senao:
            linhas.append(f"{recuo1}SENÃO:")
            for inst in no.senao:
                linhas.append(formatar_ast(inst, nivel + 2))
        return "\n".join(linhas)

    if isinstance(no, Enquanto):
        linhas = [f"{recuo}🔁 ENQUANTO_TIVER_CLOSE (L{no.linha})"]
        linhas.append(f"{recuo1}CONDIÇÃO:")
        linhas.append(formatar_ast(no.condicao, nivel + 2))
        linhas.append(f"{recuo1}CORPO:")
        for inst in no.corpo:
            linhas.append(formatar_ast(inst, nivel + 2))
        return "\n".join(linhas)

    if isinstance(no, ExpBinaria):
        return (f"{recuo}⚡ BINÁRIA [{no.operador}]\n"
                f"{formatar_ast(no.esquerda, nivel+1)}\n"
                f"{formatar_ast(no.direita, nivel+1)}")

    if isinstance(no, Literal):
        return f"{recuo}🔤 LITERAL({no.tipo}) = {no.valor!r}"

    if isinstance(no, Variavel):
        return f"{recuo}🏷️  VAR {no.nome}"

    if isinstance(no, AcessoVetor):
        return (f"{recuo}📚 VETOR {no.nome}[\n"
                f"{formatar_ast(no.indice, nivel+1)}\n"
                f"{recuo}]")

    return f"{recuo}??? {no}"