"""
Ship Anomaly 06: Infinite Loop Escape (Squadron Lovelace, Group 01)

Cycle detection and visited-state hashing for an autonomous agent's state transitions.
Each state is serialised to canonical JSON and hashed with SHA-256. A hash that has been seen
before means the agent is repeating a step, so the loop is cut before the step budget runs out.

Run:  python loop_escape.py
"""
import hashlib
import json
import sys


def state_hash(state: dict) -> str:
    """Canonical JSON (sorted keys, no spaces) -> SHA-256, so equal states always hash equally."""
    canonical = json.dumps(state, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def state_action_hash(tool_name: str, args: dict) -> str:
    """Canonical state-action hash: SHA-256 of the tool name plus its sorted JSON arguments."""
    canonical = f"{tool_name}:{json.dumps(args, sort_keys=True, separators=(',', ':'))}"
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def reflection_directive(state_hash_value: str, count: int) -> dict:
    """Structured reflection directive for the agent when the circuit breaker trips."""
    return {"directive": "REFLECT_AND_ALTERNATE", "state_hash": state_hash_value[:12], "visit_count": count,
            "instruction": "Stop repeating this action. Choose a different tool or different arguments."}


class ActionCircuitBreaker:
    """Tracks visit counts per state-action hash and trips when a count reaches max_repeats (default 2)."""

    def __init__(self, max_repeats: int = 2) -> None:
        self.max_repeats = max_repeats
        self.counts: dict[str, int] = {}

    def check(self, tool_name: str, args: dict) -> dict:
        h = state_action_hash(tool_name, args)
        self.counts[h] = self.counts.get(h, 0) + 1
        if self.counts[h] >= self.max_repeats:
            return {"allowed": False, **reflection_directive(h, self.counts[h])}
        return {"allowed": True, "state_hash": h[:12], "visit_count": self.counts[h]}


class LoopEscape:
    """Runs a transition function with visited-state hashing and cycle detection."""

    def __init__(self, transition, max_steps: int = 50):
        self.transition = transition
        self.max_steps = max_steps
        self.visited = {}          # hash -> step index where the state was first seen

    def run(self, start: dict) -> dict:
        state = start
        trace = []
        for step in range(self.max_steps):
            h = state_hash(state)
            if h in self.visited:
                cycle_len = step - self.visited[h]
                return {"status": "CYCLE_DETECTED", "steps": step, "cycle_length": cycle_len,
                        "trace": trace}
            self.visited[h] = step
            trace.append(state)
            nxt = self.transition(state)
            if nxt is None:
                return {"status": "DONE", "steps": step + 1, "cycle_length": 0, "trace": trace}
            state = nxt
        return {"status": "BUDGET_EXHAUSTED", "steps": self.max_steps, "cycle_length": 0, "trace": trace}


def looping_planner(state: dict):
    """A buggy planner that bounces between two waypoints forever."""
    return {"pos": "B" if state["pos"] == "A" else "A", "goal": state["goal"]}


def progressing_planner(state: dict):
    """A correct planner that advances one waypoint per step and stops at the goal."""
    if state["pos"] >= state["goal"]:
        return None
    return {"pos": state["pos"] + 1, "goal": state["goal"]}


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    bad = LoopEscape(looping_planner).run({"pos": "A", "goal": "C"})
    print(f"[Loop] buggy planner: {bad['status']} after {bad['steps']} steps, cycle length {bad['cycle_length']}")
    assert bad["status"] == "CYCLE_DETECTED" and bad["cycle_length"] == 2 and bad["steps"] == 2

    good = LoopEscape(progressing_planner).run({"pos": 0, "goal": 5})
    print(f"[Loop] correct planner: {good['status']} after {good['steps']} steps")
    assert good["status"] == "DONE" and good["steps"] == 6

    breaker = ActionCircuitBreaker(max_repeats=2)
    first = breaker.check("scan_sector", {"sector": "SEC-06"})
    second = breaker.check("scan_sector", {"sector": "SEC-06"})
    assert first["allowed"] and not second["allowed"] and second["directive"] == "REFLECT_AND_ALTERNATE"
    print(f"[Breaker] second identical action -> {second['directive']} (count {second['visit_count']})")

    assert state_hash({"a": 1, "b": 2}) == state_hash({"b": 2, "a": 1})   # key order does not matter
    print("[PASS] Bounty 06: cycle detected, correct planner finishes, hashing is canonical.")
