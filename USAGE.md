# How to Use

## Basic exclusions

codepack ~/project -o output.md \
  --exclude-dir node_modules \
  --exclude-dir .git \
  --exclude-dir dist

## Include only specific files

codepack ~/project -o output.md \
  --include-ext .py \
  --include-ext .js \
  --include-ext .ts

## Complex filtering

codepack ~/project -o output.md \
  --exclude-dir node_modules --exclude-dir .git \
  --exclude-glob "*.test.js" --exclude-glob "*.spec.ts" \
  --exclude-ext .min.js --exclude-ext .map \
  --max-bytes 500000

## Aliases

### Pack Python project

alias codepack-py='codepack . -o codebase.md --exclude-dir __pycache__ --exclude-dir .venv --exclude-dir .git --include-ext .py --include-ext .md'

### Pack TypeScript/Node project  

alias codepack-ts='codepack . -o codebase.md --exclude-dir node_modules --exclude-dir dist --exclude-dir .git --include-ext .ts --include-ext .js --include-ext .json --exclude-glob "*.min.js" --exclude-glob "*.d.ts"'

### Pack everything

alias codepack-all='codepack . -o codebase.md --exclude-dir node_modules --exclude-dir .git --exclude-dir dist --exclude-dir build'