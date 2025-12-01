# agents/leader.py
import json
import random
from utils.llm import call_llm

class LeaderAgent:
    def decide(self, state):
        prompt = f"""
You are the Leader of a single civilization in a turn-based simulation.
State snapshot:
{json.dumps(state, ensure_ascii=False, indent=2)}

Decide how to allocate 100 percentage points across:
- science
- culture
- military
- diplomacy

Return a single-line JSON with integer percentages summing to 100, for example:
{{"science":40,"culture":20,"military":30,"diplomacy":10}}

Only return the JSON (no extra text).
"""
        resp = call_llm(prompt, max_tokens=150, temperature=0.7)
        if resp:
            try:
                start = resp.find("{")
                end = resp.rfind("}") + 1
                if start != -1 and end != -1:
                    raw = resp[start:end]
                    j = json.loads(raw)
                    keys = ["science","culture","military","diplomacy"]
                    if all(k in j for k in keys):
                        total = sum(int(j[k]) for k in keys)
                        if total == 0:
                            raise ValueError
                        norm = {k: int(round(int(j[k]) * 100 / total)) for k in keys}
                        diff = 100 - sum(norm.values())
                        if diff != 0:
                            norm["science"] += diff
                        return norm
            except Exception:
                pass

        # fallback heuristic
        age = state.get("age", "Ancient")
        base_map = {
            "Ancient": {"science":35,"culture":20,"military":30,"diplomacy":15},
            "Classical": {"science":30,"culture":20,"military":35,"diplomacy":15},
            "Industrial": {"science":35,"culture":25,"military":25,"diplomacy":15},
            "Modern": {"science":40,"culture":20,"military":20,"diplomacy":20}
        }
        base = base_map.get(age, base_map["Ancient"]).copy()
        for k in base:
            base[k] = max(0, base[k] + random.randint(-4,4))
        total = sum(base.values())
        for k in base:
            base[k] = round(base[k] * 100 / total)
        diff = 100 - sum(base.values())
        if diff != 0:
            base["science"] += diff
        return base
