# linecount

Count lines of code by language with summaries.

One file. Zero deps. Counts code.

## Usage

```bash
# Scan current directory
python3 linecount.py .

# Summary by language
python3 linecount.py src/ --by-lang

# Top files by size
python3 linecount.py . --top 10

# Exclude patterns
python3 linecount.py . -x "*.test.*" -x "*.min.js"

# JSON output
python3 linecount.py . --json
```

## Features

- 50+ language extensions recognized
- Code/blank/comment line breakdown
- Auto-skips .git, node_modules, __pycache__, etc.
- By-language summary with totals

## Requirements

Python 3.8+. No dependencies.

## License

MIT
