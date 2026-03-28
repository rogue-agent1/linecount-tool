#!/usr/bin/env python3
"""linecount - Count lines of code by language."""
import sys, os, pathlib

LANG_MAP = {
    '.py':'Python','.js':'JavaScript','.ts':'TypeScript','.go':'Go','.rs':'Rust',
    '.c':'C','.h':'C/C++ Header','.cpp':'C++','.java':'Java','.rb':'Ruby',
    '.sh':'Shell','.bash':'Shell','.zsh':'Shell','.html':'HTML','.css':'CSS',
    '.json':'JSON','.yaml':'YAML','.yml':'YAML','.toml':'TOML','.xml':'XML',
    '.md':'Markdown','.txt':'Text','.sql':'SQL','.swift':'Swift','.kt':'Kotlin',
    '.r':'R','.R':'R','.lua':'Lua','.php':'PHP','.pl':'Perl','.ex':'Elixir',
    '.zig':'Zig','.nim':'Nim','.dart':'Dart','.vue':'Vue','.jsx':'JSX','.tsx':'TSX',
}
SKIP = {'.git','node_modules','__pycache__','.venv','venv','dist','build','.tox','target'}

def count(root, exts=None):
    stats = {}
    root = pathlib.Path(root)
    for p in root.rglob('*'):
        if any(s in p.parts for s in SKIP): continue
        if not p.is_file(): continue
        ext = p.suffix
        if exts and ext not in exts: continue
        lang = LANG_MAP.get(ext, f'Other ({ext})' if ext else 'No Extension')
        try:
            lines = len(p.read_text(errors='replace').splitlines())
        except: continue
        if lang not in stats: stats[lang] = {'files':0,'lines':0}
        stats[lang]['files'] += 1
        stats[lang]['lines'] += lines
    return stats

def main():
    args = sys.argv[1:]
    root = '.'
    for a in args:
        if a in ('-h','--help'):
            print("Usage: linecount.py [DIR] [--top N]"); return
        elif a == '--top': pass
        elif not a.startswith('-'): root = a
    top_n = int(args[args.index('--top')+1]) if '--top' in args else 0
    stats = count(root)
    if not stats: print("No files found."); return
    sorted_langs = sorted(stats.items(), key=lambda x: -x[1]['lines'])
    if top_n: sorted_langs = sorted_langs[:top_n]
    total_f, total_l = 0, 0
    print(f"{'Language':<25} {'Files':>8} {'Lines':>10}")
    print('-'*45)
    for lang, s in sorted_langs:
        print(f"{lang:<25} {s['files']:>8} {s['lines']:>10}")
        total_f += s['files']; total_l += s['lines']
    print('-'*45)
    print(f"{'TOTAL':<25} {total_f:>8} {total_l:>10}")

if __name__ == '__main__': main()
