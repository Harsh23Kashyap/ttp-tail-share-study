"""AMENDMENT-1 launcher for the sealed scripts/run_extension.py. Changes paths only, never the method.

The sealed scripts/common.py fixes the toolkit import path and the Puffer data folder (CACHE) to absolute
paths on the original laptop. This launcher puts the toolkit at ../../toolkit (package-relative) on
sys.path, imports the sealed common.py unchanged, points common.CACHE at $PUFFER_DIR (default
../../cache/datasets/puffer-data-release relative to the package, which is the original folder on the
original laptop), then runs the sealed run_extension.py unchanged with the same arguments.
Usage: [PUFFER_DIR=<folder>] python -B scripts/run_extension_amended.py [run_extension.py arguments]
Added after the seal; not part of the sealed method.
"""
import os
import runpy
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
DEFAULT_CACHE = os.path.join(PKG, "..", "..", "cache", "datasets", "puffer-data-release")
sys.path.insert(0, os.path.normpath(os.path.join(PKG, "..", "..", "toolkit")))
sys.path.insert(0, HERE)

import common  # noqa: E402  (sealed module, imported unchanged)

common.CACHE = os.path.abspath(os.environ.get("PUFFER_DIR") or DEFAULT_CACHE)
for day in ("2019-11-04T11_2019-11-05T11", "2019-11-11T11_2019-11-12T11"):
    for path in common.day_paths(day):
        if "--train-day" not in sys.argv and "--eval-day" not in sys.argv and not os.path.exists(path):
            sys.exit(f"missing input {path}; set PUFFER_DIR to the folder holding the two Puffer days")
print(f"AMENDMENT-1: CACHE = {common.CACHE}", flush=True)
sys.argv = [os.path.join(HERE, "run_extension.py")] + sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
