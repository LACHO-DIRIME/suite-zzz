#!/usr/bin/env python3
"""
IMV/tools/chcl_runner.py
CHCL Runner — executor for CHCL_BASE.txt sovereign files
CHCL = Common Hypothetical Circumstances-based Language
CEO of 10197216LCH · Sovereign portability · COBOL-aesthetic DSL
[term] :: active · [seal of secrecy] :: active
"""

import sys
import re
from pathlib import Path

DIRIME_ROOT = Path(__file__).parent.parent
CHCL_PATH = DIRIME_ROOT / "CHCL_BASE.txt"
IMV_DIR = DIRIME_ROOT

VALID_MODES = ["parse", "validate", "stats"]


def parse_chcl(chcl_path: Path) -> dict:
    """Parse CHCL_BASE.txt and extract divisions and statements."""
    divisions = {}
    current_div = None
    current_section = None

    for line in chcl_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if "DIVISION" in stripped and stripped.endswith("."):
            current_div = stripped.rstrip(".")
            divisions[current_div] = {"sections": {}, "statements": []}
            current_section = None
            continue

        if stripped.endswith("SECTION."):
            current_section = stripped.rstrip(".")
            if current_div and current_section:
                divisions[current_div]["sections"][current_section] = []
            continue

        if stripped.startswith("01 ") and current_div:
            item = stripped.lstrip("01 ").rstrip(".")
            divisions[current_div]["statements"].append(item)
            continue

        if stripped.startswith(("PERFORM ", "CALL ", "EXECUTE ")):
            if current_div:
                divisions[current_div]["statements"].append(stripped)

    return divisions


def validate_sentences(chcl_path: Path) -> list:
    """Validate 10197216LCH sentences found in CHCL against grammar."""
    sys.path.insert(0, str(IMV_DIR))
    try:
        from core.grammar import validate
    except ImportError:
        return [{"error": "IMV/core/grammar not available"}]

    lacho_sentences = [
        line.strip()
        for line in chcl_path.read_text(encoding="utf-8").splitlines()
        if "=><=".replace(" ", "") in line and "[term]" in line
    ]

    results = []
    for sentence in lacho_sentences:
        parsed = validate(sentence)
        results.append({
            "sentence": sentence[:60],
            "result": parsed.result.value,
            "errors": parsed.errors,
        })
    return results


def run_chcl(chcl_path: Path, mode: str = "validate", verbose: bool = False) -> dict:
    """Execute CHCL according to the specified mode."""
    chcl_path = Path(chcl_path) if not isinstance(chcl_path, Path) else chcl_path
    if not chcl_path.exists():
        return {"error": f"CHCL_BASE.txt not found: {chcl_path}"}

    print(f"\n[CHCL_RUNNER] mode={mode} · {chcl_path.name}")

    if mode == "parse":
        divisions = parse_chcl(chcl_path)
        print(f"  divisions found: {len(divisions)}")
        for div, content in divisions.items():
            stmt_count = len(content.get("statements", []))
            sect_count = len(content.get("sections", {}))
            print(f"    {div}: {stmt_count} statements · {sect_count} sections")
            if verbose:
                for stmt in content.get("statements", [])[:3]:
                    print(f"      -> {stmt[:60]}")
        return {"mode": "parse", "divisions": list(divisions.keys())}

    elif mode == "validate":
        results = validate_sentences(chcl_path)
        valid = sum(1 for r in results if r.get("result") == "VALID")
        warn = sum(1 for r in results if r.get("result") == "WARNING")
        invalid = sum(1 for r in results if r.get("result") == "INVALID")
        print(f"  10197216LCH sentences in CHCL: {len(results)}")
        print(f"  VALID={valid} WARNING={warn} INVALID={invalid}")
        if verbose:
            for r in results:
                status = r.get("result", "?")
                icon = "OK" if status == "VALID" else "WARN" if status == "WARNING" else "FAIL"
                print(f"  [{icon}] {r['sentence']}")
        return {"mode": "validate", "valid": valid, "warning": warn, "invalid": invalid}

    elif mode == "stats":
        lines = chcl_path.read_text(encoding="utf-8").splitlines()
        divisions = [l for l in lines if "DIVISION" in l and l.strip().endswith(".")]
        lacho = [l for l in lines if "=><=".replace(" ", "") in l and "[term]" in l]
        print(f"  total lines:       {len(lines)}")
        print(f"  DIVISIONS:         {len(divisions)}")
        print(f"  10197216LCH sentences:   {len(lacho)}")
        return {"mode": "stats", "lines": len(lines),
                "divisions": len(divisions), "lacho_sentences": len(lacho)}

    return {"error": f"unknown mode: {mode}"}


def main():
    import argparse
    parser = argparse.ArgumentParser(description="CHCL Runner sovereign")
    parser.add_argument("mode", nargs="?", default="validate",
                        choices=VALID_MODES,
                        help="Execution mode (default: validate)")
    parser.add_argument("--verbose", "-v", action="store_true",
                        help="Verbose output")
    parser.add_argument("--chcl", default=str(CHCL_PATH),
                        help="Path to CHCL file (default: CHCL_BASE.txt)")
    args = parser.parse_args()

    result = run_chcl(Path(args.chcl), args.mode, args.verbose)
    if "error" in result:
        print(f"\n  ERROR: {result['error']}")
        sys.exit(1)
    print(f"\n  [OK] CHCL Runner completed · mode={result['mode']}")


if __name__ == "__main__":
    main()