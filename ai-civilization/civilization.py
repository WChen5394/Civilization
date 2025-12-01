#!/usr/bin/env python3
# civilization.py
"""
AI Civilization Workflow Engine - Main entry (mimics werewolf project structure).
Run:
    python civilization.py --turns 30
"""

import argparse
from pathlib import Path
import json

# Import utils & agents
from utils import memory
from utils.state_manager import update_state, AGES
from agents.leader import LeaderAgent
from agents.scientist import ScientistAgent
from agents.culture import CultureAgent
from agents.military import MilitaryAgent
from agents.diplomacy import DiplomacyAgent

ROOT = Path(__file__).parent

def pretty_print_snapshot(snap):
    print(f"Turn {snap['turn']} | Age: {snap['age']}")
    print(f"  Leader alloc: {snap['leader_alloc']}")
    print(f"  Scientist: {snap['scientist']}")
    print(f"  Culture: {snap['culture']}")
    print(f"  Military: {snap['military']}")
    print(f"  Diplomacy: {snap['diplomacy']}")
    print(f"  Res: {snap['resources']} | Sci: {snap['science_points']} | Cul: {snap['culture_points']} | Army: {snap['army_strength']}")
    print("-" * 60)

def run(turns=20, seed=None):
    state = memory.load()
    if state.get("turn", 0) == 0:
        # ensure age label
        state["age"] = AGES[state["age_index"]]

    # agents
    leader = LeaderAgent()
    scientist = ScientistAgent()
    culture = CultureAgent()
    military = MilitaryAgent()
    diplomacy = DiplomacyAgent()

    for _ in range(turns):
        state["turn"] = state.get("turn", 0) + 1
        state["age"] = AGES[state["age_index"]]
        print(f"\n===== Turn {state['turn']} - Age: {state['age']} =====")

        # agents decisions (LLM-backed, with fallback)
        leader_alloc = leader.decide(state)
        scientist_act = scientist.decide(state, leader_alloc)
        culture_act = culture.decide(state, leader_alloc)
        military_act = military.decide(state, leader_alloc)
        diplomacy_act = diplomacy.decide(state, leader_alloc)

        decisions = {
            "leader_alloc": leader_alloc,
            "scientist": scientist_act,
            "culture": culture_act,
            "military": military_act,
            "diplomacy": diplomacy_act
        }

        state = update_state(state, decisions)

        # add snapshot to history persisted by memory.save
        snapshot = state["history"][-1]
        pretty_print_snapshot(snapshot)

        memory.save(state)

    print("\nSimulation finished. World state saved to memory/world_state.json")
    print("History available in memory/world_state.json -> history list")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--turns", type=int, default=20, help="number of turns to run")
    parser.add_argument("--seed", type=int, default=None, help="random seed")
    args = parser.parse_args()
    run(turns=args.turns, seed=args.seed)
