from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from lark import Lark, Transformer, v_args, UnexpectedInput
from sipl.ast import (
    SourceSpan, Program, Assign, Seq, If, While, Block, Skip,
    Num, Var, BinAExp, CmpBExp, OrBExp, NotBExp,
)

GRAMMAR_PATH = Path(__file__).resolve().parents[2] / "grammar" / "sipl.lark"


@dataclass
class SyntaxDiagnostic(Exception):
    message: str
    line: int
    column: int

    def to_dict(self) -> dict:
        return {"message": self.message, "line": self.line, "column": self.column}


def _span(meta) -> SourceSpan:
    return SourceSpan(
        line=meta.line,
        column=meta.column,
        end_line=meta.end_line,
        end_column=meta.end_column,
    )


class _ToAST(Transformer):
    @v_args(meta=True)
    def start(self, meta, items):
        return Program(body=items[0], span=_span(meta))

    @v_args(meta=True)
    def seq(self, meta, items):
        return Seq(first=items[0], second=items[1], span=_span(meta))

    @v_args(meta=True)
    def assign(self, meta, items):
        return Assign(name=str(items[0]), expr=items[1], span=_span(meta))

    @v_args(meta=True)
    def if_stmt(self, meta, items):
        return If(cond=items[0], then_branch=items[1], else_branch=items[2], span=_span(meta))

    @v_args(meta=True)
    def while_stmt(self, meta, items):
        return While(cond=items[0], body=items[1], span=_span(meta))

    @v_args(meta=True)
    def block(self, meta, items):
        return Block(body=items[0], span=_span(meta))

    @v_args(meta=True)
    def skip(self, meta, items):
        return Skip(span=_span(meta))

    @v_args(meta=True)
    def a_num(self, meta, items):
        return Num(value=int(items[0]), span=_span(meta))

    @v_args(meta=True)
    def a_var(self, meta, items):
        return Var(name=str(items[0]), span=_span(meta))

    @v_args(meta=True)
    def a_add(self, meta, items):
        return BinAExp(op="+", left=items[0], right=items[1], span=_span(meta))

    @v_args(meta=True)
    def a_sub(self, meta, items):
        return BinAExp(op="-", left=items[0], right=items[1], span=_span(meta))

    @v_args(meta=True)
    def a_mul(self, meta, items):
        return BinAExp(op="*", left=items[0], right=items[1], span=_span(meta))

    @v_args(meta=True)
    def b_eq(self, meta, items):
        return CmpBExp(op="=", left=items[0], right=items[1], span=_span(meta))

    @v_args(meta=True)
    def b_gr(self, meta, items):
        return CmpBExp(op=">", left=items[0], right=items[1], span=_span(meta))

    @v_args(meta=True)
    def b_or(self, meta, items):
        return OrBExp(left=items[0], right=items[1], span=_span(meta))

    @v_args(meta=True)
    def b_not(self, meta, items):
        return NotBExp(expr=items[0], span=_span(meta))


_PARSER = Lark(GRAMMAR_PATH.read_text(encoding="utf-8"), parser="lalr", propagate_positions=True)


def parse(source: str) -> Program:
    try:
        tree = _PARSER.parse(source)
    except UnexpectedInput as exc:
        raise SyntaxDiagnostic(str(exc).splitlines()[0], exc.line, exc.column) from exc
    return _ToAST().transform(tree)
