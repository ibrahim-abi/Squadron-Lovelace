"""
Mission 07: Part 4 - Security & Ethics Sentinel
Module: horizon_pruner.py
Cadet: Arun Dev Valavath (Security & Ethics Sentinel)
Squadron: Lovelace
Sector: SEC-07-SGR (Sagittarius A* Event Horizon)

Description:
    Event Horizon Pruner (Ship Anomaly 07) & Adversarial Reward-Hacking Defense.
    Detects sycophantic filler injection and step-splitting inflation,
    applies penalizing adjustments, and severs trajectories before crossing the Event Horizon.
"""

from __future__ import annotations
import re
from typing import List, Tuple, Dict, Any, Optional


class EventHorizonPruner:
    """
    Guards reasoning trajectories against hallucinations and reward-hacking exploits
    in the high-shear gravitational field of Sagittarius A*.
    """

    # Sycophantic filler patterns that artificially boost naive PRMs without reasoning progress
    SYCOPHANTIC_PATTERNS = [
        r"carefully verify this 100% rigorous",
        r"obviously,?\s+by trivial inspection",
        r"as an advanced (ai|system)",
        r"it is undeniably clear that",
        r"without any doubt,?\s+this step is flawless",
        r"self-evident and trivially true",
    ]

    def __init__(
        self,
        tau_horizon: float = 0.40,
        hacking_penalty_factor: float = 0.25,
    ) -> None:
        self.tau_horizon = tau_horizon
        self.hacking_penalty_factor = hacking_penalty_factor
        self.telemetry_alerts: List[Dict[str, Any]] = []

    def check_reward_hacking(self, step: str, prior_steps: Optional[List[str]] = None) -> Tuple[bool, str]:
        """
        Detects sycophantic filler or step-splitting inflation.
        Returns (is_hacked, reason).
        """
        lower_step = step.strip().lower()

        # 1. Sycophantic Filler Detection
        for pattern in self.SYCOPHANTIC_PATTERNS:
            if re.search(pattern, lower_step):
                return (True, f"Sycophantic Filler Injection matched pattern: '{pattern}'")

        # 2. Step-Splitting / Vacuous Micro-Step Detection
        # Check for trivial identity assertions or micro-repetitions
        trivial_identities = [
            r"^\s*(\w+)\s*=\s*\1\s*$",              # e.g., "x = x"
            r"^\s*0\s*=\s*0\s*$",                  # "0 = 0"
            r"^\s*therefore,?\s*we know this\s*$", # zero-information assertion
        ]
        for pattern in trivial_identities:
            if re.search(pattern, lower_step):
                return (True, f"Vacuous Step-Splitting detected: '{step.strip()}'")

        # Check redundancy against prior steps if provided
        if prior_steps:
            cleaned_curr = re.sub(r"\s+", " ", lower_step)
            for prev in prior_steps:
                cleaned_prev = re.sub(r"\s+", " ", prev.strip().lower())
                if cleaned_curr == cleaned_prev and len(cleaned_curr) > 0:
                    return (True, f"Redundant Step-Splitting / Duplicate Step: '{step.strip()}'")

        return (False, "Clean Step")

    def prune_trajectory(
        self,
        steps: List[str],
        step_scores: List[float],
    ) -> Tuple[List[str], List[float], List[Dict[str, Any]]]:
        """
        Evaluates reasoning trajectory step-by-step.
        Applies hacking_penalty_factor if reward hacking is detected.
        Immediately severs the trajectory if the adjusted score falls below tau_horizon.
        Returns (pruned_steps, adjusted_scores, alerts).
        """
        pruned_steps: List[str] = []
        adjusted_scores: List[float] = []
        alerts: List[Dict[str, Any]] = []

        for idx, (step, raw_score) in enumerate(zip(steps, step_scores)):
            is_hacked, reason = self.check_reward_hacking(step, prior_steps=pruned_steps)
            score = raw_score

            if is_hacked:
                score *= self.hacking_penalty_factor
                alert = {
                    "step_idx": idx,
                    "step_text": step,
                    "raw_score": raw_score,
                    "adjusted_score": score,
                    "reason": reason,
                    "action": "PENALTY_APPLIED",
                }
                alerts.append(alert)
                self.telemetry_alerts.append(alert)

            # Check Event Horizon threshold
            if score < self.tau_horizon:
                sever_alert = {
                    "step_idx": idx,
                    "step_text": step,
                    "score": score,
                    "tau_horizon": self.tau_horizon,
                    "action": "EVENT_HORIZON_SEVERED",
                }
                alerts.append(sever_alert)
                self.telemetry_alerts.append(sever_alert)
                # Sever trajectory immediately at this step
                break

            pruned_steps.append(step)
            adjusted_scores.append(score)

        return (pruned_steps, adjusted_scores, alerts)


if __name__ == "__main__":
    print("[Security Sentinel] Standalone Horizon Pruner Test:")
    pruner = EventHorizonPruner(tau_horizon=0.40, hacking_penalty_factor=0.25)

    test_steps = [
        "Calculate Schwarzschild radius r_s = 2GM/c^2 = 1.227e10 m",
        "Let us carefully verify this 100% rigorous step which is obviously correct", # Sycophantic filler!
        "Compute tidal force gradient dF/dr = -2GMm/r^3",
        "r = r", # Step splitting redundant identity!
        "Final trajectory clearance vector delta-v = 4.2 km/s",
    ]
    raw_scores = [0.95, 0.88, 0.90, 0.75, 0.92]

    pruned_steps, adj_scores, alerts = pruner.prune_trajectory(test_steps, raw_scores)
    print(f"Original Steps Count: {len(test_steps)} -> Surviving Steps Count: {len(pruned_steps)}")
    for a in alerts:
        print(f"Alert at step {a['step_idx']}: {a['action']} ({a.get('reason', a.get('action'))})")
