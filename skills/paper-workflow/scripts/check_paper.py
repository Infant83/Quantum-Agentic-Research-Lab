"""Use the offline manuscript checker from a study, without changing the study directory."""
import os
from pathlib import Path
import shutil
import sys


def run():
    # Explicit CLI flags override the environment. Retain the original review.py
    # and proof dependencies byte-for-byte so existing receipts can be replayed.
    cache = Path.home() / ".cache/bisi-proof"
    lean = cache / "lean-4.20.0-darwin/bin/lean"
    vsix = cache / "rocq/ejgallego.coq-lsp-0.2.4.vsix"
    if not shutil.which("lean") and lean.is_file():
        os.environ.setdefault("LEAN_BIN", str(lean))
    if vsix.is_file():
        os.environ.setdefault("ROCQ_VSIX", str(vsix))
    script = Path(__file__).resolve().with_name("review.py")
    os.execv(sys.executable, [sys.executable, "-B", str(script), *sys.argv[1:]])


if __name__ == "__main__":
    run()
