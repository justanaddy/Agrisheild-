import os
from pathlib import Path
from dotenv import dotenv_values, load_dotenv

root = Path(__file__).resolve().parents[2]
load_dotenv(root / ".env")
# The template doubles as defaults. Process variables take priority.
settings = {k: os.getenv(k, v) for k, v in dotenv_values(root / ".env.example").items()}
center = [float(settings["FIELD_CENTER_" + axis]) for axis in ("LAT", "LON")]
enabled = settings["GEE_ENABLED"].lower() == "true"
