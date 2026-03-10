#!/usr/bin/env python3
"""linecount - Count lines of code by language with summaries.

One file. Zero deps. Counts code.

Usage:
  linecount.py .                          → scan current directory
  linecount.py src/ tests/                → scan multiple dirs
  linecount.py . --top 10                 → top 10 files by lines
  linecount.py . --by-lang                → summary by language
  linecount.py . --exclude "*.test.*"     → exclude patterns
"""

import argparse
import fnmatch
import os
import sys

EXTENSIONS = {
    '.py': 'Python', '.pyw': 'Python',
    '.js': 'JavaScript', '.mjs': 'JavaScript', '.cjs': 'JavaScript',
    '.ts': 'TypeScript', '.tsx': 'TypeScript',
    '.jsx': 'JavaScript',
    '.rs': 'Rust',
    '.go': 'Go',
    '.c': 'C', '.h': 'C',
    '.cpp': 'C++', '.cc': 'C++', '.cxx': 'C++', '.hpp': 'C++',
    '.java': 'Java',
    '.rb': 'Ruby',
    '.php': 'PHP',
    '.swift': 'Swift',
    '.kt': 'Kotlin', '.kts': 'Kotlin',
    '.cs': 'C#',
    '.sh': 'Shell', '.bash': 'Shell', '.zsh': 'Shell',
    '.lua': 'Lua',
    '.r': 'R', '.R': 'R',
    '.sql': 'SQL',
    '.html': 'HTML', '.htm': 'HTML',
    '.css': 'CSS', '.scss': 'CSS', '.sass': 'CSS', '.less': 'CSS',
    '.json': 'JSON',
    '.yaml': 'YAML', '.yml': 'YAML',
    '.toml': 'TOML',
    '.xml': 'XML',
    '.md': 'Markdown', '.markdown': 'Markdown',
    '.txt': 'Text',
    '.zig': 'Zig',
    '.nim': 'Nim',
    '.ex': 'Elixir', '.exs': 'Elixir',
    '.erl': 'Erlang',
    '.hs': 'Haskell',
    '.ml': 'OCaml', '.mli': 'OCaml',
    '.vue': 'Vue',
    '.svelte': 'Svelte',
    '.dart': 'Dart',
    '.scala': 'Scala',
    '.pl': 'Perl', '.pm': 'Perl',
    '.dockerfile': 'Docker',
    '.tf': 'Terraform',
    '.proto': 'Protobuf',
    '.graphql': 'GraphQL', '.gql': 'GraphQL',
}

SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist',
             'build', '.next', 'target', '.tox', '.mypy_cache', '.pytest_cache',
             'vendor', 'deps', '_build', '.build'}


def detect_lang(path: str) -> str:
    """Detect language from file extension."""
    name = os.path.basename(path).lower()
    if name == 'dockerfile':
        return 'Docker'
    if name == 'makefile' or name == 'gnumakefile':
        return 'Makefile'
    _, ext = os.path.splitext(name)
    return EXTENSIONS.get(ext, '')


def count_file(path: str) -> dict:
    """Count lines in a file."""
    try:
        with open(path, 'r', errors='replace') as f:
            lines = f.readlines()
    except (OSError, UnicodeDecodeError):
        return {"total": 0, "code": 0, "blank": 0, "comment": 0}

    total = len(lines)
    blank = sum(1 for l in lines if not l.strip())
    # Simple comment detection (single-line only)
    comment = sum(1 for l in lines if l.strip().startswith(('#', '//', '--', ';', '%')))
    code = total - blank - comment

    return {"total": total, "code": code, "blank": blank, "comment": comment}


def scan(paths: list[str], excludes: list[str] = None, all_files: bool = False) -> list[dict]:
    """Scan directories for source files."""
    excludes = excludes or []
    results = []

    for path in paths:
        if os.path.isfile(path):
            lang = detect_lang(path) or ('Other' if all_files else '')
            if lang:
                counts = count_file(path)
                results.append({"path": path, "lang": lang, **counts})
            continue

        for root, dirs, files in os.walk(path):
            dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
            for fname in files:
                full = os.path.join(root, fname)
                rel = os.path.relpath(full, path)
                if any(fnmatch.fnmatch(rel, p) or fnmatch.fnmatch(fname, p) for p in excludes):
                    continue
                lang = detect_lang(full) or ('Other' if all_files else '')
                if lang:
                    counts = count_file(full)
                    results.append({"path": rel, "lang": lang, **counts})

    return results


def main():
    parser = argparse.ArgumentParser(description="Count lines of code by language")
    parser.add_argument("paths", nargs="*", default=["."], help="Directories/files to scan")
    parser.add_argument("--top", "-n", type=int, help="Show top N files by lines")
    parser.add_argument("--by-lang", "-l", action="store_true", help="Summary by language")
    parser.add_argument("--exclude", "-x", action="append", default=[], help="Exclude pattern")
    parser.add_argument("--all", "-a", action="store_true", help="Include unrecognized files")
    parser.add_argument("--json", action="store_true", help="JSON output")

    args = parser.parse_args()
    results = scan(args.paths, args.exclude, args.all)

    if not results:
        print("No source files found.", file=sys.stderr)
        return 1

    if args.json:
        import json
        print(json.dumps(results, indent=2))
        return 0

    if args.by_lang:
        langs = {}
        for r in results:
            lang = r["lang"]
            if lang not in langs:
                langs[lang] = {"files": 0, "code": 0, "blank": 0, "comment": 0, "total": 0}
            langs[lang]["files"] += 1
            for k in ("code", "blank", "comment", "total"):
                langs[lang][k] += r[k]

        sorted_langs = sorted(langs.items(), key=lambda x: x[1]["total"], reverse=True)
        print(f"{'Language':<16} {'Files':>6} {'Code':>8} {'Blank':>7} {'Comment':>8} {'Total':>8}")
        print("-" * 60)
        for lang, c in sorted_langs:
            print(f"{lang:<16} {c['files']:>6} {c['code']:>8} {c['blank']:>7} {c['comment']:>8} {c['total']:>8}")
        print("-" * 60)
        totals = {k: sum(c[k] for _, c in sorted_langs) for k in ("files", "code", "blank", "comment", "total")}
        print(f"{'TOTAL':<16} {totals['files']:>6} {totals['code']:>8} {totals['blank']:>7} {totals['comment']:>8} {totals['total']:>8}")
        return 0

    # Default: list files
    sorted_results = sorted(results, key=lambda x: x["total"], reverse=True)
    if args.top:
        sorted_results = sorted_results[:args.top]

    print(f"{'File':<50} {'Lang':<12} {'Code':>6} {'Total':>6}")
    print("-" * 78)
    for r in sorted_results:
        path = r["path"][:49]
        print(f"{path:<50} {r['lang']:<12} {r['code']:>6} {r['total']:>6}")

    total_code = sum(r["code"] for r in results)
    total_lines = sum(r["total"] for r in results)
    print(f"\n{len(results)} files, {total_code} code lines, {total_lines} total lines")
    return 0


if __name__ == "__main__":
    sys.exit(main())
