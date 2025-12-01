# agents/military.py
import json
import random
from utils.llm import call_llm

class MilitaryAgent:
    def decide(self, state, leader_alloc):
        prompt = f"""
You are Military AI. Given:
{json.dumps(state, ensure_ascii=False, indent=2)}
Leader military allocation: {leader_alloc.get('military',0)}%

Choose one action:
- recruit (specify integer amount)
- train
- aggressive_patrol

Return JSON e.g. {{ "action":"recruit", "amount": 3 }} or {{ "action":"train" }}
"""
        resp = call_llm(prompt, max_tokens=140, temperature=0.6)
        if resp:
            try:
                s = resp[resp.find("{"):resp.rfind("}")+1]
                j = json.loads(s)
                if j.get("action") == "recruit":
                    amt = int(j.get("amount",1))
                    return {"action":"recruit","amount": max(1, amt)}
                if j.get("action") in ("train","aggressive_patrol"):
                    return {"action": j.get("action")}
            except Exception:
                pass

        # fallback heuristic
        target_strength = 10 + state.get("turn",1)*0.5
        if state.get("army_strength",0) < target_strength and leader_alloc["military"] > 15:
            return {"action":"recruit","amount": int(max(1, leader_alloc["military"]//5))}
        if leader_alloc["military"] > 40 and random.random() < 0.15:
            return {"action":"aggressive_patrol"}
        return {"action":"train"}
