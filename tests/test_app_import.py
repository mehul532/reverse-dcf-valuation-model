import importlib
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_streamlit_app_imports_successfully():
    module = importlib.import_module("app.streamlit_app")

    assert hasattr(module, "main")


def test_app_finds_the_package_the_way_streamlit_run_starts_it():
    """`streamlit run` puts the app folder on sys.path, not the repo root."""
    code = "import runpy, sys; sys.path[0] = 'app'; runpy.run_path('app/streamlit_app.py')"
    env = {key: value for key, value in os.environ.items() if key != "PYTHONPATH"}

    result = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env=env, capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
