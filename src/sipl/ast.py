from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any


@dataclass(frozen=True)
class SourceSpan:
    line: int
    column: int
    end_line: int
    end_column: int


class Node:
    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["type"] = type(self).__name__
        return data


@dataclass(frozen=True)
class Num(Node):
    value: int
    span: SourceSpan


@dataclass(frozen=True)
class Var(Node):
    name: str
    span: SourceSpan


@dataclass(frozen=True)
class BinAExp(Node):
    op: str
    left: AExp
    right: AExp
    span: SourceSpan


AExp = Num | Var | BinAExp


@dataclass(frozen=True)
class CmpBExp(Node):
    op: str
    left: AExp
    right: AExp
    span: SourceSpan


@dataclass(frozen=True)
class OrBExp(Node):
    left: BExp
    right: BExp
    span: SourceSpan


@dataclass(frozen=True)
class NotBExp(Node):
    expr: BExp
    span: SourceSpan


BExp = CmpBExp | OrBExp | NotBExp


@dataclass(frozen=True)
class Assign(Node):
    name: str
    expr: AExp
    span: SourceSpan


@dataclass(frozen=True)
class Seq(Node):
    first: Stmt
    second: Stmt
    span: SourceSpan


@dataclass(frozen=True)
class If(Node):
    cond: BExp
    then_branch: Stmt
    else_branch: Stmt
    span: SourceSpan


@dataclass(frozen=True)
class While(Node):
    cond: BExp
    body: Stmt
    span: SourceSpan


@dataclass(frozen=True)
class Block(Node):
    body: Stmt
    span: SourceSpan


@dataclass(frozen=True)
class Skip(Node):
    span: SourceSpan


Stmt = Assign | Seq | If | While | Block | Skip


@dataclass(frozen=True)
class Program(Node):
    body: Stmt
    span: SourceSpan
