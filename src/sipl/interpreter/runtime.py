from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Any
from sipl.ast import (
    Program, Stmt, AExp, BExp, SourceSpan,
    Num, Var, BinAExp, CmpBExp, OrBExp, NotBExp,
    Assign, Seq, If, While, Block, Skip,
)


class RuntimeSIPL(Exception):
    pass


@dataclass(frozen=True)
class TraceEvent:
    kind: str
    span: SourceSpan | None
    detail: dict[str, Any]
    state: dict[str, int]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RunResult:
    state: dict[str, int]
    steps: int
    trace: list[TraceEvent]


class Interpreter:
    def __init__(self, max_steps: int = 10000) -> None:
        self.max_steps = max_steps

    def run(self, program: Program, initial_state: dict[str, int] | None = None) -> RunResult:
        state = dict(initial_state or {})
        trace: list[TraceEvent] = []
        steps = 0

        def eval_a(expr: AExp) -> int:
            if isinstance(expr, Num):
                return expr.value
            if isinstance(expr, Var):
                if expr.name not in state:
                    raise RuntimeSIPL(f"Undefined variable: {expr.name}")
                return state[expr.name]
            left = eval_a(expr.left)
            right = eval_a(expr.right)
            if expr.op == "+":
                return left + right
            if expr.op == "-":
                return left - right
            return left * right

        def eval_b(expr: BExp) -> bool:
            if isinstance(expr, CmpBExp):
                left = eval_a(expr.left)
                right = eval_a(expr.right)
                return left == right if expr.op == "=" else left > right
            if isinstance(expr, OrBExp):
                return eval_b(expr.left) or eval_b(expr.right)
            return not eval_b(expr.expr)

        def exec_stmt(stmt: Stmt) -> None:
            nonlocal steps
            steps += 1
            if steps > self.max_steps:
                raise RuntimeSIPL(f"Step limit exceeded ({self.max_steps})")

            if isinstance(stmt, Seq):
                exec_stmt(stmt.first)
                exec_stmt(stmt.second)
                return

            if isinstance(stmt, Block):
                exec_stmt(stmt.body)
                return

            trace.append(TraceEvent("BeforeStatement", stmt.span, {"stmt": type(stmt).__name__}, dict(state)))

            if isinstance(stmt, Assign):
                val = eval_a(stmt.expr)
                state[stmt.name] = val
                trace.append(TraceEvent("VarChange", stmt.span, {"var": stmt.name, "value": val}, dict(state)))
            elif isinstance(stmt, If):
                cond_val = eval_b(stmt.cond)
                trace.append(TraceEvent("ConditionCheck", stmt.cond.span, {"value": cond_val}, dict(state)))
                exec_stmt(stmt.then_branch if cond_val else stmt.else_branch)
            elif isinstance(stmt, While):
                while True:
                    cond_val = eval_b(stmt.cond)
                    trace.append(TraceEvent("ConditionCheck", stmt.cond.span, {"value": cond_val}, dict(state)))
                    if not cond_val:
                        break
                    exec_stmt(stmt.body)
            elif isinstance(stmt, Skip):
                pass

            trace.append(TraceEvent("AfterStatement", stmt.span, {"stmt": type(stmt).__name__}, dict(state)))

        exec_stmt(program.body)
        trace.append(TraceEvent("Finished", program.span, {"steps": steps}, dict(state)))
        return RunResult(state=state, steps=steps, trace=trace)
