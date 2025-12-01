# agents/culture.py
import json
import random
from utils.llm import call_llm
from data.civic_tree import CIVIC_TREE

class CultureAgent:
    def decide(self, state, leader_alloc):
        prompt = f"""
You are Culture AI. Given the civilization state:
{json.dumps(state, ensure_ascii=False, indent=2)}

Leader allocated culture: {leader_alloc.get('culture',0)}%

Choose one action:
- adopt (specify policy name)
- maintain

Return JSON like: {{ "action": "adopt", "policy": "Irrigation" }} or {{ "action": "maintain" }}
"""
        resp = call_llm(prompt, max_tokens=120, temperature=0.6)
        if resp:
            try:
                s = resp[resp.find("{"):resp.rfind("}")+1]
                j = json.loads(s)
                if j.get("action") == "adopt" and j.get("policy"):
                    return {"action":"adopt","policy": j["policy"]}
                if j.get("action") == "maintain":
                    return {"action":"maintain"}
            except Exception:
                pass

        # fallback
        age = state.get("age", "Ancient")
        for civic in CIVIC_TREE.get(age, []):
            if civic not in state.get("civ_policies", []):
                return {"action":"adopt", "policy": civic}
        return {"action":"maintain"}
