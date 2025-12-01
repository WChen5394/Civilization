# agents/diplomacy.py
import json
import random
from utils.llm import call_llm

class DiplomacyAgent:
    def decide(self, state, leader_alloc):
        prompt = f"""
You are Diplomacy AI. Given:
{json.dumps(state, ensure_ascii=False, indent=2)}
Leader diplomacy allocation: {leader_alloc.get('diplomacy',0)}%

Available actions:
- establish_relations (count)
- improve (target)
- exploit_trade (target)
- maintain

Return JSON like: {{ "action":"establish_relations", "count":1 }} or {{ "action":"improve", "target":"Neighbor_1" }}
"""
        resp = call_llm(prompt, max_tokens=160, temperature=0.6)
        if resp:
            try:
                s = resp[resp.find("{"):resp.rfind("}")+1]
                j = json.loads(s)
                return j
            except Exception:
                pass

        # fallback
        if not state.get("diplomatic_relations"):
            return {"action":"establish_relations","count":1}
        if leader_alloc.get("diplomacy",0) > 25:
            target = max(state["diplomatic_relations"], key=state["diplomatic_relations"].get)
            return {"action":"improve", "target": target}
        if leader_alloc.get("diplomacy",0) < 10:
            target = random.choice(list(state["diplomatic_relations"].keys()))
            return {"action":"exploit_trade", "target": target}
        return {"action":"maintain"}
