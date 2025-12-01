# utils/memory.py
import json
from pathlib import Path

BASE = Path("memory")
BASE.mkdir(parents=True, exist_ok=True)
FILE = BASE / "world_state.json"

AGES = ["Ancient", "Classical", "Industrial", "Modern"]

DEFAULT_STATE = {
    "age_index": 0,
    "age": AGES[0],
    "turn": 0,
    "resources": 50.0,
    "science_points": 0.0,
    "culture_points": 0.0,
    "army_strength": 5.0,
    "diplomatic_relations": {},
    "researched": [],
    "civ_policies": [],
    "history": []
}

def load():
    if FILE.exists():
        try:
            return json.loads(FILE.read_text(encoding="utf-8"))
        except Exception:
            return DEFAULT_STATE.copy()
    return DEFAULT_STATE.copy()

def save(state):
    FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
