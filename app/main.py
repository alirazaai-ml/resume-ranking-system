"""
Small test entrypoint for the Resume Screening app.

Run this file to quickly verify imports or launch the dashboard.
"""

from __future__ import annotations

from pathlib import Path
import subprocess
import sys


def main() -> int:
    """Launch the Streamlit dashboard from the project venv."""
    project_root = Path(__file__).resolve().parent.parent
    web_app = project_root / "app" / "web.py"

    try:
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", str(web_app)],
            cwd=str(project_root),
            check=True,
        )
        return 0
    except subprocess.CalledProcessError as exc:
        print(f"Failed to start Streamlit: {exc}")
        return exc.returncode or 1
    except Exception as exc:
        print(f"Unexpected error: {exc}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
