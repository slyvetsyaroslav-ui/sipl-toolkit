import json
import pytest
from pathlib import Path
from sipl.parser import parse, SyntaxDiagnostic
from sipl.interpreter.runtime import Interpreter, RuntimeSIPL
from sipl.cli import main

POSITIVE = [
    "begin skip end",
    "begin X := 5 end",
    "begin X := 1; Y := 2 end",
    "begin X := 1 + 2 * 3 end",
    "begin X := (1 + 2) * (3 - 1) end",
    "begin if X = 0 then Y := 1 else Y := 2 end",
    "begin if not X > 0 then skip else X := X - 1 end",
    "begin if X = 1 or X = 2 then Y := 1 else Y := 0 end",
    "begin while X > 0 do X := X - 1 end",
    "begin while X > 0 do begin Y := Y + 1; X := X - 1 end end",
]

NEGATIVE = [
    "",
    "X := 1",
    "begin end",
    "begin X = 1 end",
    "begin X := 1; end",
    "begin if X > 0 then Y := 1 end",
    "begin while X > 0 Y := 1 end",
    "begin X := 1 + * 2 end",
    "begin X := (1 + 2 end",
    "begin 123 := X end",
]


@pytest.mark.parametrize("src", POSITIVE)
def test_parse_positive(src):
    prog = parse(src)
    assert prog.span.line >= 1


@pytest.mark.parametrize("src", NEGATIVE)
def test_parse_negative(src):
    with pytest.raises(SyntaxDiagnostic):
        parse(src)


def test_run_gcd():
    src = Path("examples/gcd.sipl").read_text(encoding="utf-8")
    res = Interpreter().run(parse(src), {"M": 8, "N": 16})
    assert res.state == {"M": 8, "N": 8}
    assert any(e.kind == "ConditionCheck" for e in res.trace)
    assert res.trace[-1].kind == "Finished"


def test_run_pow():
    src = Path("examples/pow.sipl").read_text(encoding="utf-8")
    res = Interpreter().run(parse(src), {"X": 5, "Y": 2})
    assert res.state["R"] == 25


def test_run_fib():
    src = Path("examples/fib.sipl").read_text(encoding="utf-8")
    res = Interpreter().run(parse(src), {"N": 5})
    assert res.state["A"] == 5


def test_undefined_var():
    with pytest.raises(RuntimeSIPL):
        Interpreter().run(parse("begin X := Y + 1 end"), {})


def test_step_limit():
    with pytest.raises(RuntimeSIPL):
        Interpreter(max_steps=10).run(parse("begin while 1 = 1 do skip end"), {})


def test_cli_commands(capsys):
    assert main(["check", "examples/gcd.sipl", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["ok"] is True

    assert main(["run", "examples/pow.sipl", "--state", "X=2,Y=4", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["state"]["R"] == 16

    assert main(["trace", "examples/fib.sipl", "--state", "N=3", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["state"]["A"] == 2
    assert len(data["trace"]) > 0
