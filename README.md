# Codebase Treemap

Scan any codebase and generate a treemap visualization as a PNG image. Each rectangle represents a file, sized by line count, grouped and colored by directory.

Supports local directories and GitHub repositories.

## Requirements

- Python 3.8+
- Pillow (`pip3 install Pillow`)
- Git (only needed for cloning GitHub repos)

## Usage

```
python3 main.py <source> [options]
```

`<source>` can be:
- A local directory path
- A GitHub URL (`https://github.com/owner/repo`)
- A shorthand (`owner/repo`)

### Examples

```bash
# Local directory
python3 main.py ~/projects/my-app

# GitHub URL
python3 main.py https://github.com/pallets/flask

# Shorthand
python3 main.py pallets/flask

# Custom output file and dimensions
python3 main.py ~/projects/my-app -o my-app.png -W 2400 -H 1400

# Only scan specific file types
python3 main.py ~/projects/my-app -e .py .js .ts

# Skip tiny files
python3 main.py ~/projects/my-app --min-lines 10

# Also export the hierarchy data as JSON
python3 main.py ~/projects/my-app --json data.json
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `-o`, `--output` | `treemap.png` | Output PNG path |
| `-W`, `--width` | `1800` | Image width in pixels |
| `-H`, `--height` | `1100` | Image height in pixels |
| `-e`, `--ext` | all code files | File extensions to include |
| `--min-lines` | `0` | Minimum lines to include a file |
| `--no-collapse` | off | Keep single-child directories instead of merging them |
| `--json FILE` | off | Also save hierarchy data as JSON |

### Reading the output

- **Groups** (directories) are colored rectangles with bold header labels
- **Cells** (files) show the file name, line count, and percentage of total
- Top-level directories each get a distinct color; deeper sub-directories use darker shades
- Cell size is proportional to line count

### What gets scanned

By default, common source code extensions are included (`.py`, `.js`, `.ts`, `.go`, `.rs`, `.java`, `.c`, `.cpp`, etc.) and standard non-code directories are excluded (`.git`, `node_modules`, `__pycache__`, `dist`, `build`, etc.).

Override with `-e` to scan only specific extensions.
