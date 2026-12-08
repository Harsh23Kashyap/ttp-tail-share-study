"""Run one expensive command and keep a gzip receipt of it.

Usage: receipt_wrap.py <receipt.json.gz> [--input path ...] -- <command ...>
Added after the seal; not part of the sealed method. Exits with the command's return code.
"""
import os
import sys

# AMENDMENT-1: toolkit at ../../toolkit relative to the package.
sys.path.insert(0, os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit")))
from prt import integrity  # noqa: E402

args = sys.argv[1:]
split = args.index("--")
head, cmd = args[:split], args[split + 1:]
receipt_path, inputs = head[0], []
i = 1
while i < len(head):
    if head[i] == "--input":
        inputs.append(head[i + 1])
        i += 2
    else:
        sys.exit(f"unknown option {head[i]}")
rec = integrity.run_with_receipt(cmd, receipt_path, timeout=7200, inputs=inputs)
sys.stdout.write(rec["stdout"])
sys.stderr.write(rec["stderr"])
print(f"receipt {receipt_path}: returncode {rec['returncode']}, {rec['seconds']} s, timed_out {rec['timed_out']}")
sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)
