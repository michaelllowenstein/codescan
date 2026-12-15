#!/usr/bin/env python3

##uv --run script

import argparse
import os
import sys
import fnmatch
from pathlib import Path

# [IMPROVEMENT 4] — optional pathspec for .gitignore support
try:
    import pathspec
    HAS_PATHSPEC = True
except ImportError:
    HAS_PATHSPEC = False

BINARY_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf",
    ".zip", ".tar", ".gz", ".exe", ".dll", ".so", ".dylib"
}

def is_binary_file(path: Path) -> bool:
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return True
    try:
        with open(path, "rb") as f:
            return b"\0" in f.read(1024)
    except Exception:
        return True

# [IMPROVEMENT 3] — normalize extensions so "py" and ".py" both work
def normalize_ext(ext: str) -> str:
    ext = ext.strip()
    return ext if ext.startswith(".") else f".{ext}"

def parse_multiple_values(values):
    """Parse values that can be comma-separated or multiple arguments."""
    result = set()
    for value in values:
        parts = [v.strip() for v in value.split(",") if v.strip()]
        result.update(parts)
    return result

def should_exclude(path: Path, args):
    for d in args.exclude_dir:
        if d in path.parts:
            return True
    for pattern in args.exclude_glob:
        if fnmatch.fnmatch(path.name, pattern):
            return True
    if args.include_ext and path.suffix not in args.include_ext:
        return True
    if args.exclude_ext and path.suffix in args.exclude_ext:
        return True
    return False

# [IMPROVEMENT 2] — header now accepts optional size/line metadata
def format_header(path, fmt, size=None, lines=None):
    meta = ""
    if size is not None and lines is not None:
        meta = f" ({lines} lines, {size:,} bytes)"
    if fmt == "md":
        return f"\n## File: `{path}`{meta}\n"
    return f"\n===== FILE: {path}{meta} =====\n"

def format_code_block(content, path, fmt):
    if fmt == "md":
        lang = path.suffix.lstrip(".")
        return f"```{lang}\n{content}\n```"
    return content

# [IMPROVEMENT 4] — load .gitignore and optional .llmignore from root
def load_ignore_spec(root: Path):
    if not HAS_PATHSPEC:
        return None
    lines = []
    for fname in (".gitignore", ".llmignore"):
        ig = root / fname
        if ig.exists():
            lines.extend(ig.read_text().splitlines())
    return pathspec.PathSpec.from_lines("gitwildmatch", lines) if lines else None

def collect_files(root, args, spec=None):
    files = []
    for dirpath, _, filenames in os.walk(root):
        for name in sorted(filenames):
            path = Path(dirpath) / name
            rel = path.relative_to(root)
            # [IMPROVEMENT 4] — skip gitignored paths
            if spec and spec.match_file(str(rel)):
                continue
            if should_exclude(rel, args):
                continue
            files.append(path)
    return files

# [IMPROVEMENT 1] — write a file tree before any file contents
def write_file_tree(out, files, root, fmt):
    lines = []
    for f in sorted(files, key=lambda p: p.relative_to(root)):
        rel = f.relative_to(root)
        depth = len(rel.parts) - 1
        indent = "  " * depth
        lines.append(f"{indent}- {rel.parts[-1]}")

    if fmt == "md":
        out.write("## Project Structure\n\n```\n")
        out.write("\n".join(lines))
        out.write("\n```\n\n---\n")
    else:
        out.write("\n===== PROJECT STRUCTURE =====\n")
        out.write("\n".join(lines))
        out.write("\n==============================\n")

def main():
    parser = argparse.ArgumentParser(
        description="Pack a codebase into a single text or markdown file for LLMs",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
        Examples:
        # Basic usage
        %(prog)s /path/to/project -o output.md

        # Exclude multiple directories
        %(prog)s /path/to/project -o output.md --exclude-dir node_modules --exclude-dir .git --exclude-dir dist

        # Exclude multiple file patterns
        %(prog)s /path/to/project -o output.md --exclude-glob "*.test.js" --exclude-glob "*.spec.ts"

        # Include only specific extensions
        %(prog)s /path/to/project -o output.md --include-ext .py --include-ext .js --include-ext .ts

        # Exclude specific extensions
        %(prog)s /path/to/project -o output.md --exclude-ext .min.js --exclude-ext .map

        # Combine multiple options
        %(prog)s /path/to/project -o output.md \\
            --exclude-dir node_modules --exclude-dir .git \\
            --exclude-glob "*.test.*" --exclude-glob "*.lock" \\
            --include-ext .py --include-ext .js \\
            --max-bytes 500000
        """
    )
    parser.add_argument("root", help="Root directory to scan")
    parser.add_argument("-o", "--output", required=True, help="Output file path")
    parser.add_argument(
        "-f", "--format",
        choices=["txt", "md"],
        default="md",
        help="Output format (default: md)"
    )
    parser.add_argument(
        "-ix", "--include-ext",
        action="append", default=[], metavar="EXT",
        help="Extensions to include (e.g. --include-ext .py,.js or --include-ext .py --include-ext .js)"
    )
    parser.add_argument(
        "-xx", "--exclude-ext",
        action="append", default=[], metavar="EXT",
        help="Extensions to exclude"
    )
    parser.add_argument(
        "-xd", "--exclude-dir",
        action="append", default=[], metavar="DIR",
        help="Directories to exclude"
    )
    parser.add_argument(
        "-xg", "--exclude-glob",
        action="append", default=[], metavar="PATTERN",
        help="Glob patterns to exclude"
    )
    parser.add_argument("--max-bytes", type=int, default=200_000)

    args = parser.parse_args()

    # [IMPROVEMENT 3] — normalize extensions and wire parse_multiple_values
    args.include_ext = {normalize_ext(e) for e in parse_multiple_values(args.include_ext)}
    args.exclude_ext = {normalize_ext(e) for e in parse_multiple_values(args.exclude_ext)}
    args.exclude_dir = set(parse_multiple_values(args.exclude_dir))
    args.exclude_glob = set(parse_multiple_values(args.exclude_glob))

    root = Path(args.root).resolve()
    if not root.exists():
        print(f"Error: Root directory '{root}' does not exist", file=sys.stderr)
        sys.exit(1)
    if not root.is_dir():
        print(f"Error: '{root}' is not a directory", file=sys.stderr)
        sys.exit(1)

    output = Path(args.output)

    print(f"📁 Scanning: {root}")
    if args.include_ext:
        print(f"✅ Including extensions: {', '.join(sorted(args.include_ext))}")
    if args.exclude_ext:
        print(f"❌ Excluding extensions: {', '.join(sorted(args.exclude_ext))}")
    if args.exclude_dir:
        print(f"🚫 Excluding directories: {', '.join(sorted(args.exclude_dir))}")
    if args.exclude_glob:
        print(f"🔍 Excluding patterns: {', '.join(sorted(args.exclude_glob))}")
    print(f"📏 Max file size: {args.max_bytes:,} bytes")
    if not HAS_PATHSPEC:
        print("⚠️  pathspec not installed — .gitignore/.llmignore support disabled (uv add pathspec)")
    print()

    # [IMPROVEMENT 4] — load ignore spec before collecting files
    spec = load_ignore_spec(root)

    files = collect_files(root, args, spec=spec)

    # [IMPROVEMENT 7] — sort by extension then relative path for stable, grouped output
    files = sorted(files, key=lambda p: (p.suffix, p.relative_to(root)))

    files_written = 0
    total_bytes = 0
    skipped_binary = 0
    skipped_truncated = 0

    with open(output, "w", encoding="utf-8") as out:
        # Write document header
        if args.format == "md":
            out.write(f"# Codebase Export: {root.name}\n\n")
            out.write(f"**Generated from:** `{root}`\n\n")
            out.write(f"**Total files scanned:** {len(files)}\n\n")
            out.write("---\n")

        # [IMPROVEMENT 1] — file tree goes here, before any file content
        write_file_tree(out, files, root, args.format)

        for file in files:
            rel = file.relative_to(root)

            if is_binary_file(file):
                skipped_binary += 1
                continue

            size = file.stat().st_size

            # [IMPROVEMENT 5] — truncate large files instead of skipping entirely
            if size > args.max_bytes:
                try:
                    raw = file.read_text(encoding="utf-8", errors="replace")
                except Exception as e:
                    print(f"⚠️  Error reading {rel}: {e}", file=sys.stderr)
                    continue
                truncated = raw[:args.max_bytes]
                truncated += f"\n\n[TRUNCATED: file exceeded {args.max_bytes:,} byte limit]\n"
                lines_count = truncated.count("\n") + 1
                # [IMPROVEMENT 2] — metadata in header
                out.write(format_header(rel, args.format, size=size, lines=lines_count))
                out.write(format_code_block(truncated, file, args.format))
                out.write("\n")
                print(f"✂️  Truncated {rel} ({size:,} bytes)", file=sys.stderr)
                skipped_truncated += 1
                files_written += 1
                total_bytes += args.max_bytes
                continue

            try:
                content = file.read_text(encoding="utf-8", errors="replace")
            except Exception as e:
                print(f"⚠️  Error reading {rel}: {e}", file=sys.stderr)
                continue

            lines_count = content.count("\n") + 1

            # [IMPROVEMENT 2] — pass size and line count into header
            out.write(format_header(rel, args.format, size=size, lines=lines_count))
            out.write(format_code_block(content, file, args.format))
            out.write("\n")

            files_written += 1
            total_bytes += size

    # [IMPROVEMENT 6] — token estimate in summary
    estimated_tokens = total_bytes // 4
    fits_128k = estimated_tokens < 128_000
    fits_200k = estimated_tokens < 200_000

    print(f"✅ Successfully wrote {output}")
    print(f"   Files scanned:     {len(files)}")
    print(f"   Files written:     {files_written}")
    print(f"   Truncated:         {skipped_truncated}")
    print(f"   Binary skipped:    {skipped_binary}")
    print(f"   Total size:        {total_bytes:,} bytes ({total_bytes / 1024:.1f} KB)")
    print(f"   ~Est. tokens:      {estimated_tokens:,}  (1 token ≈ 4 bytes)")
    if fits_128k:
        print(f"   Context fit:       ✅ fits 128k window")
    elif fits_200k:
        print(f"   Context fit:       ✅ fits 200k window (tight for 128k)")
    else:
        print(f"   Context fit:       ⚠️  exceeds 200k — consider filtering more aggressively")
    print()

if __name__ == "__main__":
    main()