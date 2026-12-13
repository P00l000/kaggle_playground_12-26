import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = "https://github.com/P00l000/kaggle_playground_12-26.git"
DEST = Path("/tmp/repo")
NOTEBOOK = Path("src/train.ipynb")

# Prefer files bundled in the Kaggle kernel. This avoids failing when the
# GitHub repository is empty or is not reachable.
local_root = Path(__file__).resolve().parent
local_notebook = local_root / NOTEBOOK

if local_notebook.is_file():
    workdir = local_root
else:
    if DEST.exists():
        shutil.rmtree(DEST)
    subprocess.run(["git", "clone", "--depth", "1", REPO, str(DEST)], check=True)
    workdir = DEST

notebook = workdir / NOTEBOOK
if not notebook.is_file():
    raise FileNotFoundError(
        f"Notebook not found: {notebook}. The GitHub repository may be empty. "
        "Make sure src/train.ipynb is committed and pushed, or push it in the "
        "kaggle_launcher directory."
    )

subprocess.run([sys.executable, "-m", "pip", "install", "-q", "tabpfn"], check=True)

requirements = workdir / "requirements.txt"
if requirements.is_file():
    subprocess.run(
        [sys.executable, "-m", "pip", "install", "-q", "-r", str(requirements)],
        check=True,
    )

os.chdir(workdir)
env = {**os.environ, "PYTHONPATH": str(workdir)}
subprocess.run([
    sys.executable,
    "-m",
    "jupyter",
    "nbconvert",
    "--to", "notebook",
    "--execute", str(NOTEBOOK),
    "--output-dir", "/kaggle/working",
    "--output", "result.ipynb",
    "--ExecutePreprocessor.timeout=-1",
], env=env, check=True)
