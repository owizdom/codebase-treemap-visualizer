"""Scan a directory tree and collect line counts for code files."""

import os
from pathlib import Path

CODE_EXTENSIONS = {
    '.py', '.js', '.ts', '.tsx', '.jsx', '.java', '.c', '.cpp', '.cc', '.cxx',
    '.h', '.hpp', '.hxx', '.cs', '.go', '.rs', '.rb', '.php', '.swift',
    '.kt', '.kts', '.scala', '.lua', '.r', '.m', '.mm',
    '.sh', '.bash', '.zsh', '.fish', '.ps1',
    '.html', '.htm', '.css', '.scss', '.sass', '.less', '.vue', '.svelte',
    '.sql', '.graphql', '.gql', '.proto',
    '.yaml', '.yml', '.toml', '.json', '.xml',
    '.ex', '.exs', '.erl', '.clj', '.cljs',
    '.zig', '.nim', '.v', '.d', '.f90',
    '.pl', '.pm', '.elm', '.hs', '.ml', '.fs',
    '.dart', '.groovy', '.gradle', '.sol', '.vy',
    '.tf', '.hcl',
}

EXCLUDE_DIRS = {
    '.git', 'node_modules', '__pycache__', '.venv', 'venv', 'env',
    '.tox', '.mypy_cache', '.pytest_cache', 'dist', 'build', '.build',
    '.next', '.nuxt', 'target', 'bin', 'obj', 'out',
    '.idea', '.vscode', '.vs', 'vendor', 'Pods',
    '.cache', '.parcel-cache', 'coverage', '.eggs',
    'site-packages', '.gradle', '.cargo',
}


def count_lines(path):
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            return sum(1 for _ in f)
    except (IOError, OSError):
        return 0


def scan(root_path, extensions=None, excluded=None, min_lines=0):
    root = Path(root_path).resolve()
    extensions = extensions or CODE_EXTENSIONS
    excluded = excluded or EXCLUDE_DIRS
    tree = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(
            d for d in dirnames if d not in excluded and not d.startswith('.')
        )
        rel = Path(dirpath).resolve().relative_to(root)
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if extensions and fpath.suffix.lower() not in extensions:
                continue
            lines = count_lines(fpath)
            if lines < max(1, min_lines):
                continue
            parts = list(rel.parts) + [fname] if str(rel) != '.' else [fname]
            node = tree
            for p in parts[:-1]:
                node = node.setdefault(p, {})
            node[parts[-1]] = lines
    return tree
