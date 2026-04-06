"""
LANG_DESIGN_IDE — main.py
CLI entry point. Phase 1 v0.1.0
Usage:
  python3 main.py stats
  python3 main.py validate --text "TRUST ..." --lang 10197216LCH
  python3 main.py tokenize --text "TRUST ..." --lang 10197216LCH
  python3 main.py validate --file LANG/samples/lacho.lang
"""
from __future__ import annotations
import sys, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

MODULES = {
    "token":     "CORE/token/token.py",
    "lexer":     "CORE/lexer/lexer.py",
    "grammar":   "CORE/grammar/grammar.py",
    "parser":    "CORE/parser/parser.py",
    "validator": "TOOLS/validator/validator.py",
}


def cmd_stats(args):
    root = Path(__file__).parent
    print("LANG_DESIGN_IDE v0.1.0 — module status")
    print("=" * 40)
    for name, rel in MODULES.items():
        exists = (root / rel).exists()
        status = "[READY]" if exists else "[MISSING]"
        print(f"  {status}  {name:<12} {rel}")
    print("=" * 40)


def cmd_validate(args):
    from TOOLS.validator.validator import validate_lacho, validate_cookie_dog
    text = args.text or ""
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    lang = (args.lang or "10197216LCH").upper()
    if lang == "10197216CKKDG":
        for line in text.splitlines():
            if line.strip():
                r = validate_cookie_dog(line)
                print(r.summary())
    else:
        for line in text.splitlines():
            if line.strip():
                r = validate_lacho(line)
                print(r.summary())
                if r.errors:
                    for e in r.errors:
                        print(f"  ERROR: {e}")


def cmd_tokenize(args):
    from CORE.lexer.rules import make_lacho_lexer, make_generic_lexer
    text = args.text or ""
    lang = (args.lang or "10197216LCH").upper()
    lexer = make_lacho_lexer() if lang == "10197216LCH" else make_generic_lexer()
    stream = lexer.tokenize(text)
    for tok in stream.tokens:
        if tok.value not in ("\n", ""):
            print(f"  {tok.type.value:<16} '{tok.value}'  L{tok.line}:C{tok.col}")


def main():
    parser = argparse.ArgumentParser(description="LANG_DESIGN_IDE CLI")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("stats", help="Show module status")

    val_p = sub.add_parser("validate", help="Validate text or file")
    val_p.add_argument("--text", default="")
    val_p.add_argument("--file", default="")
    val_p.add_argument("--lang", default="10197216LCH")

    tok_p = sub.add_parser("tokenize", help="Tokenize text")
    tok_p.add_argument("--text", default="")
    tok_p.add_argument("--lang", default="10197216LCH")

    args = parser.parse_args()
    if args.command == "stats":       cmd_stats(args)
    elif args.command == "validate":  cmd_validate(args)
    elif args.command == "tokenize":  cmd_tokenize(args)
    else:                             parser.print_help()


if __name__ == "__main__":
    main()
