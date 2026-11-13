"""
Mission 07: Part 3 - Data & Payload Specialist
Module: prm_evaluator.py
Cadet: Areej Ilyas (Data & Payload Specialist)
Squadron: Lovelace
Sector: SEC-07-SGR (Sagittarius A* Event Horizon)

Description:
    Process Reward Model (PRM) Evaluator, step-level trajectory reductions,
    ORM vs. PRM false-positive benchmark, and Math-Shepherd Monte Carlo supervision.
"""

from __future__ import annotations
import math
from typing import List, Dict, Any, Callable, Tuple


class ProcessRewardEvaluator:
    """Evaluates intermediate reasoning steps and aggregates trajectory-level quality."""

    @staticmethod
    def reduce_min(step_scores: List[float]) -> float:
        """Weakest-link detector: minimum of all step scores."""
        if not step_scores:
            return 0.0
        return min(step_scores)

    @staticmethod
    def reduce_prod(step_scores: List[float]) -> float:
        """Joint validity probability: product of all step scores."""
        if not step_scores:
            return 0.0
        product = 1.0
        for s in step_scores:
            product *= s
        return product

    @staticmethod
    def reduce_geometric_mean(step_scores: List[float]) -> float:
        """Length-normalized quality: (prod r_t)^(1/T)."""
        if not step_scores:
            return 0.0
        prod = ProcessRewardEvaluator.reduce_prod(step_scores)
        T = len(step_scores)
        return math.pow(prod, 1.0 / T)

    def evaluate_trajectory(
        self,
        step_scores: List[float],
    ) -> Dict[str, float]:
        """Calculates min, product, and geometric mean across a trajectory."""
        return {
            "min": self.reduce_min(step_scores),
            "prod": self.reduce_prod(step_scores),
            "geometric_mean": self.reduce_geometric_mean(step_scores),
        }

    @staticmethod
    def math_shepherd_estimation(
        rollout_answers: List[Any],
        ground_truth: Any,
    ) -> Tuple[float, float]:
        """
        Math-Shepherd Monte Carlo automated supervision.
        Given M simulated rollouts from intermediate step z_t:
            y_soft = (1/M) * sum(I(ans(z_j) == y*))
            y_hard = 1.0 if y_soft > 0 else 0.0
        Returns (y_soft, y_hard).
        """
        if not rollout_answers:
            return (0.0, 0.0)

        matches = sum(1 for ans in rollout_answers if ans == ground_truth)
        m = len(rollout_answers)
        y_soft = matches / float(m)
        y_hard = 1.0 if y_soft > 0.0 else 0.0
        return (y_soft, y_hard)


class OutcomeRewardEvaluator:
    """Naive Outcome Reward Model (ORM) that scores only the final answer."""

    @staticmethod
    def evaluate(final_answer: Any, ground_truth: Any) -> float:
        """Assigns 1.0 if the final answer matches ground truth, 0.0 otherwise."""
        return 1.0 if final_answer == ground_truth else 0.0


def run_orm_vs_prm_benchmark() -> Dict[str, Any]:
    """
    Demonstrates the classic ORM False-Positive Trap:
    A student derivation arrives at the correct final answer (+6),
    but makes two cancelling sign errors in intermediate steps.
    """
    # Problem: Solve 2x - 4 = 8  ==> 2x = 12 ==> x = 6
    # Flawed trajectory with cancelling errors:
    # Step 1: 2x - 4 = 8  ==> 2x = 8 - 4 = 4   [Sign error 1: subtracted 4 instead of adding]
    # Step 2: 2x = 4      ==> x = 4 + 2 = 6   [Arithmetic/algebraic error 2: added 2 instead of dividing]
    flawed_trajectory_steps = [
        "2x - 4 = 8 => 2x = 8 - 4 = 4",
        "2x = 4 => x = 4 + 2 = 6",
    ]
    step_scores = [0.05, 0.05]  # PRM assigns near-zero to invalid logic
    final_answer = 6
    ground_truth = 6

    # 1. ORM evaluation
    orm_score = OutcomeRewardEvaluator.evaluate(final_answer, ground_truth)

    # 2. PRM evaluation
    prm = ProcessRewardEvaluator()
    prm_metrics = prm.evaluate_trajectory(step_scores)

    return {
        "flawed_steps": flawed_trajectory_steps,
        "final_answer": final_answer,
        "ground_truth": ground_truth,
        "orm_score": orm_score,  # 1.0 (False positive!)
        "prm_min": prm_metrics["min"],  # 0.05 (Caught the flaw)
        "prm_prod": prm_metrics["prod"],  # 0.0025 (Severe penalty)
        "prm_geom_mean": prm_metrics["geometric_mean"],  # 0.05
    }


if __name__ == "__main__":
    print("[Data Specialist] Standalone PRM & Math-Shepherd Test:")
    prm = ProcessRewardEvaluator()

    # Step reductions
    test_scores = [0.95, 0.90, 0.85, 0.40]
    metrics = prm.evaluate_trajectory(test_scores)
    print(f"Step Scores: {test_scores}")
    print(f"PRM Min (Weakest Link): {metrics['min']:.4f}")
    print(f"PRM Prod (Joint Prob):  {metrics['prod']:.4f}")
    print(f"PRM Geom Mean:          {metrics['geometric_mean']:.4f}")

    # ORM vs PRM Benchmark
    bench = run_orm_vs_prm_benchmark()
    print("\n--- ORM vs. PRM False-Positive Benchmark ---")
    print(f"ORM Score (Final Answer Only): {bench['orm_score']} [FALSE POSITIVE TRAP!]")
    print(f"PRM Min Score (Step-level):    {bench['prm_min']} [DEFECT DETECTED]")

    # Math-Shepherd supervision
    rollouts = [6, 4, 6, 8, 6]  # 3 of 5 match ground-truth 6
    soft, hard = ProcessRewardEvaluator.math_shepherd_estimation(rollouts, ground_truth=6)
    print(f"\nMath-Shepherd Rollouts: {rollouts} (Target: 6)")
    print(f"Soft Label: {soft:.2f}, Hard Label: {hard:.2f}")
