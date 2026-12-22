if __name__ == "__main__":
    from pathlib import Path
    import runpy

    runpy.run_path(str(Path(__file__).resolve().parent / "src" / "aviso.py"), run_name="__main__")
    raise SystemExit(1)

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.main import setup
