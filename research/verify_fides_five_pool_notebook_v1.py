"""Execute mentor notebook's read-only calculation cells without a Jupyter kernel."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks/FIDES_FIVE_POOL_PAPER_RESULTS_2026-11-25.ipynb"
OUTPUT = ROOT / "results/mentor_review_2026-11-25/verification.json"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    notebook = nbformat.read(NOTEBOOK, as_version=4)
    nbformat.validate(notebook)
    namespace = {"__name__": "__notebook_check__"}
    count = 0
    with contextlib.redirect_stdout(io.StringIO()):
        for index, cell in enumerate(notebook.cells):
            if cell.cell_type == "code":
                exec(compile(cell.source, f"{NOTEBOOK.name}:cell-{index}", "exec"), namespace)
                count += 1
    if count != 4:
        raise AssertionError(f"Expected four read-only notebook cells; found {count}")
    record = {"status": "passed", "code_cells_executed": count,
              "notebook_sha256": sha(NOTEBOOK),
              "figure_sha256": sha(ROOT / "paper/figures/fides_five_field_curves_v1.png"),
              "builder_sha256": sha(ROOT / "research/build_fides_five_pool_notebook_v1.py"),
              "verifier_sha256": sha(Path(__file__))}
    OUTPUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    main()
