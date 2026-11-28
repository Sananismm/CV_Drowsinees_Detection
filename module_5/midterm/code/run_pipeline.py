#!/usr/bin/env python3
"""Run SG1 -> SG2 -> SG3 adapter -> SG4 -> SG5 on a saved video or a camera.

Thin entry point for the post-midterm submission layout. The implementation
stays in module_5/midterm/pipeline.py so existing imports, tests and commands keep
working. All arguments are passed through unchanged; see code/README.md.
"""
import runpy

import _root  # noqa: F401  (adds the repository root to sys.path)

if __name__ == "__main__":
    runpy.run_module("module_5.midterm.pipeline", run_name="__main__", alter_sys=True)
