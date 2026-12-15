# codescan

Scan a local codebase into a single Markdown or plain-text file, ready to paste into any LLM context window — no authentication, no API calls, no private repo exposure.

---

## Features

- Outputs a single `.md` or `.txt` file containing all readable source files
- Prepends a file-tree overview so the LLM understands project structure before reading code
- Per-file metadata (line count, byte size) in every header
- Graceful truncation of oversized files instead of silent skipping
- Respects `.gitignore` and optional `.llmignore` (requires `pathspec`)
- Estimated token count and context-window fit check in the summary output
- Stable, extension-grouped file ordering for consistent diffs

---

## Requirements

```shell
# Core — no dependencies required for basic use
python3 codescan.py ...

# Optional — enables .gitignore / .llmignore support
uv add pathspec
# or
pip install pathspec
```

---

## Usage

```shell
codescan.py <root> -o <output> [options]
```

### Arguments

| Argument | Short | Description |
| --- | --- | --- |
| `root` | — | Root directory to scan |
| `--output` | `-o` | Output file path (required) |
| `--format` | `-f` | Output format: `md` (default) or `txt` |
| `--include-ext` | `-ix` | Only include these extensions |
| `--exclude-ext` | `-xx` | Skip these extensions |
| `--exclude-dir` | `-xd` | Skip these directory names |
| `--exclude-glob` | `-xg` | Skip files matching these glob patterns |
| `--max-bytes` | — | Per-file size limit before truncation (default: `200000`) |

---

## Common Examples

### Minimal — scan everything, output markdown

```shell
python3 codescan.py ./my-project -o context.md
```

---

### .NET / C# microservice (skip build artifacts and generated files)

```shell
python3 codescan.py ./my-service -o context.md \
  --exclude-dir bin \
  --exclude-dir obj \
  --exclude-dir .git \
  --include-ext .cs,.csproj,.json,.md
```

---

### Python project (respect gitignore, skip tests and notebooks)

```shell
python3 codescan.py ./my-package -o context.md \
  --exclude-dir __pycache__ \
  --exclude-dir .venv \
  --exclude-dir .git \
  --exclude-glob "*.test.py" \
  --exclude-glob "*.ipynb" \
  --include-ext .py,.toml,.md,.txt
```

---

### Node.js / TypeScript (exclude deps and build output)

```shell
python3 codescan.py ./my-app -o context.md \
  --exclude-dir node_modules \
  --exclude-dir dist \
  --exclude-dir .git \
  --exclude-glob "*.min.js" \
  --exclude-glob "*.map" \
  --exclude-glob "*.lock" \
  --include-ext .ts,.tsx,.js,.json,.md
```

---

### Angular + backend monorepo (focused review, tight token budget)

```shell
python3 codescan.py ./my-repo -o context.md \
  --exclude-dir node_modules \
  --exclude-dir dist \
  --exclude-dir obj \
  --exclude-dir bin \
  --exclude-dir .git \
  --exclude-glob "*.spec.ts" \
  --exclude-glob "*.lock" \
  --include-ext .ts,.cs,.json,.md \
  --max-bytes 100000
```

---

### Plain-text output (for models that handle raw text better than markdown)

```shell
python3 codescan.py ./my-project -o context.txt -f txt \
  --exclude-dir .git
```

---

## Output Structure

The generated file follows this layout, which is optimised for LLM context ingestion:

```
# Codebase Export: my-project

Generated from: /home/user/my-project
Total files scanned: 42

---

## Project Structure        ← file tree first, primes structural understanding

  - src/
    - main.py
    - utils.py
  - tests/
    - test_main.py

---

## File: `src/main.py`  (120 lines, 3,240 bytes)    ← per-file metadata

```py
...file contents...
```

## File: `src/utils.py`  (80 lines, 1,950 bytes)

...

```

---

## Summary Output

After each run the script prints a summary to stdout:

```

✅ Successfully wrote context.md
   Files scanned:     38
   Files written:     35
   Truncated:         1
   Binary skipped:    2
   Total size:        142,800 bytes (139.5 KB)
   ~Est. tokens:      35,700  (1 token ≈ 4 bytes)
   Context fit:       ✅ fits 128k window

```

The token estimate is a rough guide (`total_bytes / 4`). Actual token counts vary by model tokenizer.

---

## .llmignore

Place a `.llmignore` file in your project root to define LLM-specific exclusions without modifying `.gitignore`. It uses the same gitignore wildmatch syntax:

```gitignore
# .llmignore
migrations/
*.generated.cs
appsettings.Development.json
```

Requires `pathspec` to be installed.

---

## Tips for Fitting Large Codebases

- Use `--include-ext` to scope to only the languages being reviewed
- Set `--max-bytes 50000` to cap any single file and reduce noise
- Add `--exclude-glob "*.lock"` and `--exclude-glob "*.min.*"` — these are almost never useful in LLM context
- Check the `~Est. tokens` line in the summary; aim for under 80k tokens to leave room for a long system prompt and response
- Use `.llmignore` for fixtures, seed data, and auto-generated files that inflate token count without adding signal
