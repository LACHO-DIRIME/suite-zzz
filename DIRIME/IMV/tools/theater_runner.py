#!/usr/bin/env python3
"""
IMV/tools/theater_runner.py
Theater Runner — sovereign executor for .theater and .gate files
Parses CMD_* macros from .theater files and executes them.
APP_16 upgrade: parallel execution of up to 3 theater files via subprocess pool.
[term] :: active · [seal of secrecy] :: active
"""

import sys
import re
import subprocess
import concurrent.futures
from pathlib import Path

THEATER_DIR = Path(__file__).parent.parent / "RUNTIME" / "THEATER"
IMV_DIR = Path(__file__).parent.parent / "IMV"

VALID_MACROS = ["macro_temprano", "macro_tarde", "macro_cierre"]
MAX_PARALLEL = 3


def parse_theater(theater_path: Path) -> dict:
    """Parse a .theater file and extract CMDs per macro block."""
    macros = {}
    current_macro = None
    in_block = False

    for line in theater_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()

        for macro in VALID_MACROS:
            if stripped.startswith(macro) and "{" in stripped:
                current_macro = macro
                in_block = True
                macros[current_macro] = []
                break

        if stripped == "}" and in_block:
            in_block = False
            current_macro = None
            continue

        if in_block and current_macro and stripped.startswith("# CMD_"):
            match = re.match(r"#\s*CMD_(\w+):\s*(.+)", stripped)
            if match:
                macros[current_macro].append({
                    "name": match.group(1),
                    "cmd": match.group(2).strip(),
                })

    return macros


def execute_macro(macro_name: str, theater_file: str = "rational_day.theater",
                  dry_run: bool = False) -> dict:
    """Execute all CMD_* entries of a specific macro."""
    theater_path = THEATER_DIR / theater_file
    if not theater_path.exists():
        return {"error": f"theater not found: {theater_path}"}

    macros = parse_theater(theater_path)
    if macro_name not in macros:
        return {"error": f"macro '{macro_name}' not found in {theater_file}"}

    results = []
    for entry in macros[macro_name]:
        cmd = entry["cmd"]
        print(f"  -> CMD_{entry['name']}: {cmd}")

        if dry_run:
            results.append({"cmd": entry["name"], "status": "dry_run", "output": cmd})
            continue

        try:
            proc = subprocess.run(
                cmd, shell=True, capture_output=True, text=True,
                timeout=60, cwd=str(IMV_DIR)
            )
            status = "ok" if proc.returncode == 0 else "error"
            output = proc.stdout.strip() or proc.stderr.strip()
            print(f"     [{status.upper()}] {output[:80]}")
            results.append({"cmd": entry["name"], "status": status, "output": output})
        except subprocess.TimeoutExpired:
            results.append({"cmd": entry["name"], "status": "timeout", "output": ""})
        except Exception as exc:
            results.append({"cmd": entry["name"], "status": "error", "output": str(exc)})

    return {"macro": macro_name, "theater": theater_file,
            "results": results, "total": len(results)}


def run_parallel(theater_files: list, macro_name: str, dry_run: bool = False) -> list:
    """APP_16: execute the same macro across up to MAX_PARALLEL theater files concurrently."""
    files = theater_files[:MAX_PARALLEL]
    print(f"\n[THEATER_RUNNER] parallel · macro={macro_name} · files={len(files)}")

    all_results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_PARALLEL) as pool:
        futures = {
            pool.submit(execute_macro, macro_name, f, dry_run): f
            for f in files
        }
        for future in concurrent.futures.as_completed(futures):
            theater_file = futures[future]
            try:
                result = future.result()
                all_results.append(result)
            except Exception as exc:
                all_results.append({"theater": theater_file, "error": str(exc)})

    return all_results


def list_macros(theater_file: str = "rational_day.theater") -> None:
    """List available macros and their CMDs."""
    theater_path = THEATER_DIR / theater_file
    if not theater_path.exists():
        print(f"theater not found: {theater_path}")
        return

    macros = parse_theater(theater_path)
    print(f"\ntheater: {theater_file}")
    for macro, cmds in macros.items():
        print(f"  {macro}: {len(cmds)} CMD(s)")
        for cmd in cmds:
            print(f"    CMD_{cmd['name']}: {cmd['cmd'][:60]}")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Theater Runner sovereign")
    parser.add_argument("macro", nargs="?",
                        choices=VALID_MACROS + ["list"],
                        help="Macro to run or 'list' to see available")
    parser.add_argument("--theater", default="rational_day.theater",
                        help="Theater file (default: rational_day.theater)")
    parser.add_argument("--parallel", nargs="+", metavar="FILE",
                        help=f"Run macro on up to {MAX_PARALLEL} theater files in parallel")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show CMDs without executing")
    args = parser.parse_args()

    if not args.macro or args.macro == "list":
        list_macros(args.theater)
        return

    if args.parallel:
        results = run_parallel(args.parallel, args.macro, args.dry_run)
        total_ok = sum(
            sum(1 for r in res.get("results", []) if r["status"] in ("ok", "dry_run"))
            for res in results if "results" in res
        )
        print(f"\n  [OK] parallel complete · theaters={len(results)} · cmds_ok={total_ok}")
        return

    print(f"\n[THEATER_RUNNER] {args.macro} · {args.theater}")
    result = execute_macro(args.macro, args.theater, args.dry_run)

    if "error" in result:
        print(f"  ERROR: {result['error']}")
        sys.exit(1)

    ok = sum(1 for r in result["results"] if r["status"] in ("ok", "dry_run"))
    print(f"\n  [OK] {ok}/{result['total']} CMDs completed")


if __name__ == "__main__":
    main()