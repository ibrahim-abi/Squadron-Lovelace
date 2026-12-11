"""
Ship Anomaly 11: Twin-Nucleus Swarm Deadlock & Correlated Echo Collapse (Squadron Lovelace, Group 01)

Restores AURA Subsystem 11 in three steps:
1. Wait-for graph: a three-way Coffman circular wait (Astrogation -> ProtocolValidator ->
   PayloadBuilder -> Astrogation) is found by a 3-colour DFS in O(|V| + |E|) (GRAY back-edge).
2. Supervisor arbiter: the lowest-priority wait on the cycle is pre-empted, deterministically.
3. Log-odds diversity quorum: homogeneous sensor clones (rho >= 0.50) that flip their vote
   without new evidence are flagged as an echo chamber, and the weighted verdict decides.

The detector, arbiter and quorum are imported from the squadron's own Mission 11 code
(mission-11/deadlock_byzantine_sentinel.py and mission-11/blackboard_debate_consensus.py).

Run:  python andromeda_deadlock_quorum.py
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
M11 = HERE.parent.parent / "mission-11"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


deadlock = _load("m11_deadlock", M11 / "deadlock_byzantine_sentinel.py")
blackboard = _load("m11_blackboard", M11 / "blackboard_debate_consensus.py")


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    # wait_graph: the Wait-For digraph that the 3-colour DFS traverses
    wait_graph = deadlock.WaitForGraphMonitor()
    mon = wait_graph
    mon.add_wait_edge("Astrogation", "ProtocolValidator", priority=9)
    mon.add_wait_edge("ProtocolValidator", "PayloadBuilder", priority=7)
    mon.add_wait_edge("PayloadBuilder", "Astrogation", priority=2)
    res = deadlock.SupervisorDeadlockArbiter.resolve_deadlock(mon)
    print(f"[Wait-for] cycle found: {res.detected_cycle}")
    print(f"[Arbiter] pre-empted {res.preempted_edge}; cycle after = {res.post_resolution_cycle}")
    assert res.detected_cycle and res.detected_cycle[0] == res.detected_cycle[-1]
    assert not res.post_resolution_cycle

    V = blackboard.AgentVote
    votes = [
        V("NucleusAnalyst", +1, reliability_p=0.92, confidence_c=0.95),
        V("CloneSensorA", -1, reliability_p=0.55, confidence_c=0.60),
        V("CloneSensorB", -1, reliability_p=0.55, confidence_c=0.60, prior_vote=+1, cited_new_evidence=False),
    ]
    agg = blackboard.DebateConsensusAggregator(correlation_alert_threshold=0.50)
    decision = agg.aggregate_quorum(votes, correlation_rho=0.82)
    print(f"[Quorum] unweighted={decision.unweighted_verdict} weighted={decision.weighted_verdict} "
          f"margin={decision.weighted_margin} echo={decision.echo_chamber_warning} "
          f"flips={decision.sycophancy_flips_detected}")
    assert decision.unweighted_verdict == -1 and decision.weighted_verdict == +1
    assert decision.echo_chamber_warning and decision.sycophancy_flips_detected == 1
    print("[PASS] Bounty 11: 3-colour DFS found the circular wait, the arbiter broke it, "
          "and the log-odds quorum overrode the echo chamber.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
