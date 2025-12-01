# utils/state_manager.py
import random
from datetime import datetime
from pathlib import Path
from data.tech_tree import TECH_TREE
from data.civic_tree import CIVIC_TREE

AGES = ["Ancient", "Classical", "Industrial", "Modern"]

def log_text(msg):
    Path("memory").mkdir(parents=True, exist_ok=True)
    with open("memory/history.log", "a", encoding="utf-8") as f:
        f.write(f"[{datetime.utcnow().isoformat()}Z] {msg}\n")

def update_state(state, decisions):
    # unpack
    leader_alloc = decisions["leader_alloc"]
    scientist_act = decisions["scientist"]
    culture_act = decisions["culture"]
    military_act = decisions["military"]
    diplomacy_act = decisions["diplomacy"]

    age_idx = state.get("age_index", 0)
    age = AGES[age_idx]

    # baseline incomes
    base_income = 10 + age_idx * 5
    state["resources"] = state.get("resources", 0.0) + base_income * (1 + random.uniform(-0.1, 0.12))

    # apply leader allocations -> point gains
    state["science_points"] = state.get("science_points", 0.0) + max(0.5, leader_alloc["science"] / 10.0) * random.uniform(0.8, 1.2)
    state["culture_points"] = state.get("culture_points", 0.0) + max(0.2, leader_alloc["culture"] / 15.0) * random.uniform(0.8, 1.2)
    state["army_strength"] = state.get("army_strength", 0.0) + max(0.1, leader_alloc["military"] / 20.0) * random.uniform(0.9, 1.1)

    # Scientist action
    if scientist_act.get("action") == "research" and scientist_act.get("target"):
        cost = 10 + 5 * age_idx
        prob = min(0.95, 0.2 + state["science_points"] / 50.0 + leader_alloc["science"] / 200.0)
        if state["resources"] >= cost and random.random() < prob:
            state["resources"] -= cost
            if scientist_act["target"] not in state["researched"]:
                state["researched"].append(scientist_act["target"])
            state["science_points"] = max(0.0, state["science_points"] - 5.0)
            log_text(f"Researched {scientist_act['target']} (age {age})")
        else:
            state["science_points"] += 1.0
    elif scientist_act.get("action") == "mini_research":
        state["science_points"] += 0.5

    # Culture action
    if culture_act.get("action") == "adopt":
        policy = culture_act.get("policy")
        if policy and policy not in state["civ_policies"] and state["culture_points"] >= 5:
            state["civ_policies"].append(policy)
            state["culture_points"] = max(0.0, state["culture_points"] - 5.0)
            log_text(f"Adopted policy {policy} in {age}")

    # Military action
    if military_act.get("action") == "recruit":
        amount = int(military_act.get("amount", 1))
        cost = amount * 3
        if state["resources"] >= cost:
            state["resources"] -= cost
            state["army_strength"] += amount * random.uniform(0.8, 1.2)
            log_text(f"Recruited {amount} units")
    elif military_act.get("action") == "aggressive_patrol":
        state["army_strength"] += 1.5
        for k in list(state["diplomatic_relations"].keys()):
            state["diplomatic_relations"][k] -= 2.0
        log_text("Performed aggressive patrol (relations degraded)")

    # Diplomacy action
    if diplomacy_act.get("action") == "establish_relations":
        for i in range(diplomacy_act.get("count", 1)):
            name = f"Neighbor_{state.get('turn',0)}_{i}"
            state["diplomatic_relations"][name] = 10.0 + random.uniform(-2, 5)
            log_text(f"Established relation with {name}")
    elif diplomacy_act.get("action") == "improve" and diplomacy_act.get("target"):
        t = diplomacy_act["target"]
        state["diplomatic_relations"][t] = state["diplomatic_relations"].get(t, 0) + max(0.1, leader_alloc["diplomacy"]/20.0) * random.uniform(0.8, 1.3)
    elif diplomacy_act.get("action") == "exploit_trade" and diplomacy_act.get("target"):
        t = diplomacy_act["target"]
        gain = 5 + random.uniform(0,3)
        state["resources"] += gain
        state["diplomatic_relations"][t] = state["diplomatic_relations"].get(t, 0) - 1.5
        log_text(f"Exploited trade with {t} for +{gain:.1f} resources")

    # Passive policies
    for p in state.get("civ_policies", []):
        if "Irrigation" in p:
            state["resources"] += 0.5
        if "Mass Education" in p:
            state["science_points"] += 0.7

    # Age progression check
    progress = (len(state.get("researched", [])) * 10) + (state.get("culture_points", 0.0) + state.get("science_points", 0.0)) * 0.5 + state.get("army_strength", 0.0)
    state["last_progress"] = progress
    adv_threshold = 25 + state.get("age_index",0) * 40
    advanced = False
    if progress >= adv_threshold and state.get("age_index",0) < len(AGES) - 1:
        state["age_index"] = state.get("age_index",0) + 1
        state["age"] = AGES[state["age_index"]]
        advanced = True
        log_text(f"Advanced to {state['age']} (turn {state.get('turn',0)})")

    # ensure non-negatives
    for k in ["resources","science_points","culture_points","army_strength"]:
        state[k] = max(0.0, state.get(k, 0.0))

    # snapshot history
    snapshot = {
        "turn": state.get("turn"),
        "age": state.get("age"),
        "leader_alloc": decisions["leader_alloc"],
        "scientist": decisions["scientist"],
        "culture": decisions["culture"],
        "military": decisions["military"],
        "diplomacy": decisions["diplomacy"],
        "resources": round(state["resources"], 2),
        "science_points": round(state["science_points"], 2),
        "culture_points": round(state["culture_points"], 2),
        "army_strength": round(state["army_strength"], 2),
        "researched": list(state.get("researched", [])),
        "civ_policies": list(state.get("civ_policies", [])),
        "diplomatic_relations": {k: round(v,1) for k,v in state.get("diplomatic_relations", {}).items()}
    }
    state.setdefault("history", []).append(snapshot)
    return state
