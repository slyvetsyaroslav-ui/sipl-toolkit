from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from sipl.parser import parse, SyntaxDiagnostic
from sipl.interpreter.runtime import Interpreter, RuntimeSIPL


def _parse_state(raw: str | None) -> dict[str, int]:
    if not raw:
        return {}
    result: dict[str, int] = {}
    for pair in raw.split(","):
        k, v = pair.split("=")
        result[k.strip()] = int(v.strip())
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="sipl")
    ap.add_argument("command", choices=["parse", "check", "run", "trace"])
    ap.add_argument("file", type=Path)
    ap.add_argument("--state", default="")
    ap.add_argument("--max-steps", type=int, default=10000)
    ap.add_argument("--json", action="store_true", dest="as_json")
    args = ap.parse_args(argv)

    source = args.file.read_text(encoding="utf-8")
    try:
        prog = parse(source)
    except SyntaxDiagnostic as err:
        if args.as_json:
            print(json.dumps({"ok": False, "error": err.to_dict()}))
        else:
            print(f"Syntax error at {err.line}:{err.column}: {err.message}", file=sys.stderr)
        return 1

    if args.command == "check":
        print(json.dumps({"ok": True}) if args.as_json else "OK")
        return 0

    if args.command == "parse":
        print(json.dumps(prog.to_dict(), indent=2))
        return 0

    try:
        res = Interpreter(max_steps=args.max_steps).run(prog, _parse_state(args.state))
    except RuntimeSIPL as err:
        if args.as_json:
            print(json.dumps({"ok": False, "error": str(err)}))
        else:
            print(f"Runtime error: {err}", file=sys.stderr)
        return 2

    if args.command == "run":
        print(json.dumps({"state": res.state, "steps": res.steps}) if args.as_json else str(res.state))
        return 0

    payload = {"state": res.state, "steps": res.steps, "trace": [e.to_dict() for e in res.trace]}
    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
