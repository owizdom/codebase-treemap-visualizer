"""Resolve a source target to a local directory, cloning from GitHub if needed."""

import re
import sys
import tempfile
import subprocess


def resolve_source(target):
    """Resolve a target string to (local_path, tempdir_or_None, repo_name).

    Accepts:
      - A local directory path              -> (path, None, dir_name)
      - https://github.com/owner/repo[/...] -> clones, returns (cloned_path, tempdir, repo_name)
      - github.com/owner/repo[/...]         -> clones, returns (cloned_path, tempdir, repo_name)
      - owner/repo shorthand                -> clones, returns (cloned_path, tempdir, repo_name)
    """
    url, repo_name = _to_github_url(target)
    if url is None:
        from pathlib import Path
        return (target, None, Path(target).resolve().name)

    tmpdir = tempfile.mkdtemp(prefix='treemap_')
    print(f'Cloning {url} ...', file=sys.stderr)
    try:
        subprocess.run(
            ['git', 'clone', '--depth', '1', url, tmpdir],
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as e:
        print(f'Error cloning repository: {e.stderr.strip()}', file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError:
        print('Error: git is not installed or not in PATH', file=sys.stderr)
        sys.exit(1)

    return (tmpdir, tmpdir, repo_name)


def _to_github_url(target):
    """Return (clone_url, repo_name) if target looks like a repo reference, else (None, None)."""
    # Full HTTPS URL
    if target.startswith('https://github.com/'):
        repo_path = _extract_repo_path(target[len('https://github.com/'):])
        if repo_path:
            repo_name = repo_path.split('/')[1]
            return (f'https://github.com/{repo_path}.git', repo_name)
        return (None, None)

    # Without scheme
    if target.startswith('github.com/'):
        repo_path = _extract_repo_path(target[len('github.com/'):])
        if repo_path:
            repo_name = repo_path.split('/')[1]
            return (f'https://github.com/{repo_path}.git', repo_name)
        return (None, None)

    # owner/repo shorthand: exactly one slash, no spaces, no dot before the slash
    if re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', target):
        owner, repo = target.split('/')
        if '.' not in owner:
            return (f'https://github.com/{owner}/{repo}.git', repo)

    return (None, None)


def _extract_repo_path(path):
    """Extract 'owner/repo' from a path like 'owner/repo/tree/main/...'."""
    parts = path.strip('/').split('/')
    if len(parts) >= 2 and parts[0] and parts[1]:
        repo = parts[1].removesuffix('.git')
        return f'{parts[0]}/{repo}'
    return None
