#!/usr/bin/env python3
"""CLI entrypoint: scan a codebase (local or GitHub) and generate a treemap PNG."""

import os
import sys
import json
import shutil
import argparse
from pathlib import Path

from treemap.scanner import scan
from treemap.hierarchy import to_hierarchy, collapse_singles, Node
from treemap.render import render
from treemap.git import resolve_source


def main():
    ap = argparse.ArgumentParser(
        description='Scan a codebase and generate a treemap PNG'
    )
    ap.add_argument(
        'source',
        help='Directory path, GitHub URL, or owner/repo shorthand',
    )
    ap.add_argument(
        '-o', '--output', default=None, help='Output PNG (default: output/<name>.png)'
    )
    ap.add_argument('-W', '--width', type=int, default=1800, help='Image width (default: 1800)')
    ap.add_argument(
        '-H', '--height', type=int, default=1100, help='Image height (default: 1100)'
    )
    ap.add_argument(
        '-e', '--ext', nargs='*', help='File extensions to include (e.g. .py .js)'
    )
    ap.add_argument('--min-lines', type=int, default=0, help='Minimum lines per file')
    ap.add_argument(
        '--no-collapse', action='store_true', help='Keep single-child directories'
    )
    ap.add_argument('--json', metavar='FILE', help='Also save hierarchy as JSON')
    args = ap.parse_args()

    local_path, tmpdir, name = resolve_source(args.source)

    # Output goes to output/ folder, named after the repo/directory
    output_dir = Path('output')
    output_dir.mkdir(exist_ok=True)
    output = args.output or str(output_dir / f'{name}.png')

    try:
        if not os.path.isdir(local_path):
            print(f"Error: '{args.source}' is not a directory", file=sys.stderr)
            sys.exit(1)

        exts = None
        if args.ext:
            exts = {e if e.startswith('.') else f'.{e}' for e in args.ext}

        print(f'Scanning {local_path}...', file=sys.stderr)
        tree = scan(local_path, extensions=exts, min_lines=args.min_lines)
        data = to_hierarchy(tree, name)

        if not args.no_collapse:
            data = collapse_singles(data)

        if args.json:
            with open(args.json, 'w') as f:
                json.dump(data, f, indent=2)
            print(f'JSON saved to {args.json}', file=sys.stderr)

        root = Node(data)
        print(f'Found {root.value:,} lines in {name}', file=sys.stderr)
        render(root, args.width, args.height, output)
    finally:
        if tmpdir:
            shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == '__main__':
    main()
