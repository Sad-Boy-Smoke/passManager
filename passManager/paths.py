from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DB_PATH = DATA_DIR / "secretPass.db"
CONFIG_PATH = DATA_DIR / "data.ini"
