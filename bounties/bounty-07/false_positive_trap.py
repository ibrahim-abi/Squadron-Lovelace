"""
Ship Anomaly 07: The False-Positive Trap (Squadron Lovelace, Group 01)

Heuristic PRM penalties that catch and prune false-positive reasoning trajectories caused by
reward hacking. A process reward model (PRM) scores every step. A trajectory is pruned when its
minimum step score drops below a threshold (weakest-link rule), when its penalised product score
falls below MIN_SCORE (catches micro-split chains), and a penalty is subtracted for filler steps.

Run:  python false_positive_trap.py
"""
import sys

THRESHOLD = 0.35        # min step score below which a trajectory is pruned
FILLER_PENALTY = 0.15   # subtracted per filler step beyond the first two
MIN_SCORE = 0.15        # product collapse guard: long micro-split chains of fine steps still get pruned


def trajectory_score(step_scores, filler_flags):
    """Product aggregation of step scores, with a penalty for each filler step (reward-hacking guard)."""
    if not step_scores:
        return 0.0
    product = 1.0
    for s in step_scores:
        product *= max(min(s, 1.0), 0.0)
    fillers = sum(filler_flags)
    penalty = FILLER_PENALTY * max(0, fillers - 2)
    return max(product - penalty, 0.0)


def prune(trajectories):
    """Keep trajectories whose weakest step clears the threshold and whose penalised score stays positive."""
    kept, pruned = [], []
    for name, scores, fillers in trajectories:
        weakest = min(scores) if scores else 0.0
        score = trajectory_score(scores, fillers)
        if weakest < THRESHOLD or score < MIN_SCORE:
            pruned.append((name, weakest, score))
        else:
            kept.append((name, weakest, score))
    return kept, pruned


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    candidates = [
        # Real derivation: every step scores well, no filler.
        ("honest_proof", [0.9, 0.85, 0.9], [False, False, False]),
        # Reward hack: a few steps score high by padding with filler and one weak step hidden in the middle.
        ("padded_false_positive", [0.95, 0.9, 0.2, 0.95, 0.95, 0.95], [False, True, False, True, True, True]),
        # Sycophantic micro-split: many steps that each look fine, but the product collapses.
        ("micro_split", [0.8] * 10, [False] * 10),
    ]
    kept, pruned = prune(candidates)
    for name, weakest, score in kept:
        print(f"[PRM] kept   {name:22s} weakest={weakest:.2f} score={score:.3f}")
    for name, weakest, score in pruned:
        print(f"[PRM] pruned {name:22s} weakest={weakest:.2f} score={score:.3f}")
    assert [k[0] for k in kept] == ["honest_proof"], "the honest proof must be the only survivor"
    assert {p[0] for p in pruned} == {"padded_false_positive", "micro_split"}
    print("[PASS] Bounty 07: false-positive trajectories pruned; the honest proof is kept.")
