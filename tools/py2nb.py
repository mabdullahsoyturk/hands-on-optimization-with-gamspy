"""Build an executed notebook from a jupytext percent-format source file.

Usage:
    python tools/py2nb.py SOURCE.py NOTEBOOK.ipynb [--no-execute] [--timeout SECONDS]
    python tools/py2nb.py --clean NOTEBOOK.ipynb      # only sanitize an existing notebook

Steps:
1. Convert the percent-format source to a notebook with jupytext.
2. Uncomment IPython magics in the Colab install block (`# %pip ...`, `# !gamspy ...`).
3. Execute the notebook with its own folder as working directory.
4. Sanitize outputs: merge stream outputs, drop the GAMS parameter echo and
   redact local paths, and remove volatile execution metadata.
5. Fail if any cell produced an error.
"""

from __future__ import annotations

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

import jupytext
import nbformat
from nbclient import NotebookClient

MAGIC = re.compile(r"^(\s*)# ([%!].*)$")
HOME = str(Path.home())
TEMP = tempfile.gettempdir()
REPO = str(Path(__file__).resolve().parents[1])


def uncomment_magics(nb: nbformat.NotebookNode) -> None:
    for cell in nb.cells:
        if cell.cell_type != "code":
            continue
        lines = cell.source.splitlines()
        if not any("google.colab" in line for line in lines):
            continue
        cell.source = "\n".join(MAGIC.sub(r"\1\2", line) for line in lines)


def redact(text: str) -> str:
    for path, label in [(TEMP, "<tmp>"), (REPO, "<repo>"), (HOME, "~")]:
        for variant in {path, path.replace("\\", "/"), path.replace("\\", "\\\\")}:
            text = text.replace(variant, label)
    return text


def strip_gams_echo(text: str) -> str:
    """Remove the GAMS parameter echo block, which lists local files and the license."""
    out, skipping = [], False
    for line in text.splitlines(keepends=True):
        if line.startswith("--- Applying:") or line.startswith("--- GAMS Parameters defined"):
            skipping = True
            continue
        if skipping and (line.startswith("    ") or not line.strip()):
            continue
        skipping = False
        if line.lstrip().startswith(("License ", "Licensee:")):
            continue
        out.append(line)
    return "".join(out)


def sanitize(nb: nbformat.NotebookNode) -> list[str]:
    errors = []
    for index, cell in enumerate(nb.cells):
        cell.metadata.pop("execution", None)
        if cell.cell_type != "code":
            continue
        merged: list[nbformat.NotebookNode] = []
        for output in cell.get("outputs", []):
            if output.output_type == "stream":
                if merged and merged[-1].output_type == "stream" and merged[-1].name == output.name:
                    merged[-1].text += output.text
                    continue
                merged.append(output)
            else:
                if output.output_type == "error":
                    errors.append(f"cell {index}: {output.ename}: {output.evalue}")
                merged.append(output)
        for output in merged:
            if output.output_type == "stream":
                output.text = redact(strip_gams_echo(output.text))
            elif "data" in output:
                for key, value in output.data.items():
                    if key.startswith("text/") and isinstance(value, str):
                        output.data[key] = redact(value)
        cell.outputs = merged
    nb.metadata.pop("jupytext", None)
    nb.metadata["kernelspec"] = {"display_name": "Python 3 (ipykernel)", "language": "python", "name": "python3"}
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("notebook", type=Path, nargs="?")
    parser.add_argument("--no-execute", action="store_true")
    parser.add_argument("--clean", action="store_true", help="sanitize an existing notebook in place")
    parser.add_argument("--timeout", type=int, default=3600, help="per-cell timeout in seconds")
    args = parser.parse_args()

    if args.clean:
        target = args.source
        nb = nbformat.read(target, as_version=4)
    else:
        if args.notebook is None:
            parser.error("NOTEBOOK.ipynb is required unless --clean is given")
        target = args.notebook
        nb = jupytext.read(args.source)
        uncomment_magics(nb)
        if not args.no_execute:
            target.parent.mkdir(parents=True, exist_ok=True)
            client = NotebookClient(
                nb,
                timeout=args.timeout,
                kernel_name="python3",
                allow_errors=True,
                resources={"metadata": {"path": str(target.parent.resolve())}},
            )
            client.execute()

    errors = sanitize(nb)
    nbformat.validate(nb)
    nbformat.write(nb, target)
    if errors:
        print(f"{target}: execution errors:\n  " + "\n  ".join(errors), file=sys.stderr)
        return 1
    print(f"{target}: ok")
    return 0


if __name__ == "__main__":
    os.environ.setdefault("PYDEVD_DISABLE_FILE_VALIDATION", "1")
    sys.exit(main())
