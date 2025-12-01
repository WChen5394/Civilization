# agents/scientist.py
import json
import random
from utils.llm import call_llm
from data.tech_tree import TECH_TREE

class ScientistAgent:
    def decide(self, state, leader_alloc):
        prompt = f"""
You are Scientist AI. Given the civilization state:
{json.dumps(state, ensure_ascii=False, indent=2)}

Leader allocated science: {leader_alloc.get('science',0)}%

Choose one action:
- research (specify target tech string)
- mini_research (small progress)

Return JSON like: {{"action":"research","target":"Agriculture"}} or {{"action":"mini_research"}}
"""
        resp = call_llm(prompt, max_tokens=120, temperature=0.6)
        if resp:
            try:
                start = resp.find("{")
                end = resp.rfind("}")+1
                raw = resp[start:end]
                j = json.loads(raw)
                if j.get("action") == "research" and j.get("target"):
                    return {"action":"research", "target": j["target"]}
                if j.get("action") == "mini_research":
                    return {"action":"mini_research", "target": None}
            except Exception:
                pass

        # fallback: pick next unseen tech in current age
        age = state.get("age", "Ancient")
        for t in TECH_TREE.get(age, []):
            if t not in state.get("researched", []):
                return {"action":"research","target":t}
        return {"action":"mini_research", "target": None}
