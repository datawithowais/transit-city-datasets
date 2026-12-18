"""Execute every notebook in notebooks/ in place, so the saved copies carry their outputs.

Usage:  py -3 src/run_notebooks.py [slug ...]
Needs nbclient, nbformat and ipykernel.
"""
import os
import sys
import time

import nbformat
from nbclient import NotebookClient

HERE = os.path.dirname(os.path.abspath(__file__))
NB_DIR = os.path.join(os.path.dirname(HERE), "notebooks")


def run(path):
    nb = nbformat.read(path, as_version=4)
    NotebookClient(nb, timeout=600, kernel_name="python3", resources={"metadata": {"path": NB_DIR}}).execute()
    nbformat.write(nb, path)
    errors = [o for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.output_type == "error"]
    images = sum(1 for c in nb.cells if c.cell_type == "code" for o in c.get("outputs", [])
                 if "image/png" in o.get("data", {}))
    return len(errors), images


if __name__ == "__main__":
    want = set(sys.argv[1:])
    status = []
    for f in sorted(os.listdir(NB_DIR)):
        if f.endswith(".ipynb") and (not want or f[:-6] in want):
            t0 = time.time()
            try:
                e, im = run(os.path.join(NB_DIR, f))
                status.append((f, "ok" if not e else f"{e} errors", im, round(time.time() - t0)))
            except Exception as ex:  # keep going and report
                status.append((f, f"failed: {type(ex).__name__}: {str(ex)[:300]}", 0, round(time.time() - t0)))
            print(*status[-1], flush=True)
