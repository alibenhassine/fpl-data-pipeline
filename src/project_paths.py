from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SRC_DIR.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
GAMEWEEK_DIR = RAW_DIR / "gameweek-live"
BOOTSTRAP_DIR = RAW_DIR / "bootstrap-static"