from __future__ import annotations

import sys
import os

# Ensure project root is on sys.path so `app` package is importable
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import pytest
