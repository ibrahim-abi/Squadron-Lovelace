"""
Master Test Suite for Mission 07: Sagittarius A* - Gravitational Search Horizon
Course: Conversational AI (Winter Semester 2026/27)
Squadron: Lovelace
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import math
import pytest
from tot_solver import ThoughtNode, TreeOfThoughtsSolver
from mcts_protocol import MCTSNode, MCTSProtocolEngine
from prm_evaluator import ProcessRewardEvaluator, OutcomeRewardEvaluator, run_orm_vs_prm_benchmark
from horizon_pruner import EventHorizonPruner


# ==========================================
# PART 1: Tree of Thoughts (ToT) Tests
# ==========================================

def test_tot_trajectory_reconstruction():
    root = ThoughtNode(thought_state="Root State")
    c1 = ThoughtNode(thought_state="Step 1", parent=root)
    c2 = ThoughtNode(thought_state="Step 2", parent=c1)
    trajectory = c2.get_trajectory()
    assert trajectory == ["Root State", "Step 1", "Step 2"]


def test_tot_beam_search_budget_and_pruning():
    root = ThoughtNode(thought_state="Initial State")
    solver = TreeOfThoughtsSolver(beam_width=2, max_expansions=5, prune_threshold=0.50)

    def mock_generator(node: ThoughtNode):
        return [
            f"{node.thought_state} -> High (0.9)",
            f"{node.thought_state} -> Mid (0.6)",
            f"{node.thought_state} -> Low (0.2)",
        ]

    def mock_evaluator(thought: str, parent: ThoughtNode) -> float:
        if "High" in thought:
            return 0.90
        elif "Mid" in thought:
            return 0.60
        return 0.20

    best = solver.bfs_beam_search(root, mock_generator, mock_evaluator, max_depth=4)
    # Check that expansion count respected budget
    assert solver.expansion_count <= 5
    # Check that low score branches were pruned
    assert solver.pruned_nodes_count > 0
    # Check that best node has high step score
    assert best.step_score >= 0.60


def test_tot_dfs_backtracking():
    root = ThoughtNode(thought_state="Root")
    solver = TreeOfThoughtsSolver(beam_width=2, max_expansions=8, prune_threshold=0.50)

    def mock_gen(node: ThoughtNode):
        return [f"{node.thought_state}.A", f"{node.thought_state}.B"]

    def mock_eval(thought: str, parent: ThoughtNode) -> float:
        if "A" in thought:
            return 0.85
        return 0.30  # will be pruned and trigger backtracking

    best = solver.dfs_backtrack_search(root, mock_gen, mock_eval, max_depth=3)
    assert solver.expansion_count <= 8
    assert "A" in best.thought_state
    assert best.step_score == 0.85


# ==========================================
# PART 2: MCTS & PUCT Tests
# ==========================================

def test_mcts_puct_formula():
    parent = MCTSNode(state="Root")
    parent.visit_count = 10

    child = MCTSNode(state="Action 1", prior_prob=0.8, parent=parent)
    child.visit_count = 2
    child.value_sum = 1.6  # Q = 1.6 / 2 = 0.8

    # PUCT = Q + c * P * sqrt(N_parent) / (1 + N_child)
    # Q = 0.8
    # c = 1.414
    # U = 1.414 * 0.8 * sqrt(10) / (1 + 2) = 1.414 * 0.8 * 3.162277 / 3 = 1.19277
    # Expected PUCT ~= 0.8 + 1.19277 = 1.99277
    score = child.puct_score(c_puct=1.414)
    expected_q = 0.8
    expected_u = 1.414 * 0.8 * (math.sqrt(10) / 3.0)
    assert pytest.approx(score, rel=1e-4) == (expected_q + expected_u)


def test_mcts_full_protocol_convergence():
    root = MCTSNode(state="Start")
    engine = MCTSProtocolEngine(c_puct=1.414)

    def candidate_gen(node: MCTSNode):
        return [
            (f"{node.state} -> Suboptimal", 0.5),
            (f"{node.state} -> Optimal", 0.5),
        ]

    def rollout_eval(node: MCTSNode) -> float:
        return 0.90 if "Optimal" in node.state else 0.20

    best_action = engine.run_search(
        root=root,
        iterations=25,
        candidate_generator=candidate_gen,
        rollout_evaluator=rollout_eval,
    )
    assert "Optimal" in best_action.state
    assert best_action.visit_count > 10
    assert best_action.q_value > 0.80


# ==========================================
# PART 3: Process Reward Model (PRM) Tests
# ==========================================

def test_prm_step_reductions():
    prm = ProcessRewardEvaluator()
    scores = [0.8, 0.9, 0.5]

    # min = 0.5
    # prod = 0.8 * 0.9 * 0.5 = 0.36
    # geom_mean = (0.36)^(1/3) ~= 0.71137866
    metrics = prm.evaluate_trajectory(scores)
    assert metrics["min"] == 0.5
    assert pytest.approx(metrics["prod"], rel=1e-5) == 0.36
    assert pytest.approx(metrics["geometric_mean"], rel=1e-5) == math.pow(0.36, 1.0 / 3.0)


def test_orm_vs_prm_false_positive_benchmark():
    bench = run_orm_vs_prm_benchmark()
    # ORM assigns 1.0 because final answer is mathematically matching
    assert bench["orm_score"] == 1.0
    # PRM assigns a low score because intermediate algebraic step was defective
    assert bench["prm_min"] == 0.05
    assert bench["prm_prod"] < 0.01


def test_math_shepherd_estimation():
    rollouts = ["answer_A", "answer_B", "answer_A", "answer_A"]
    soft, hard = ProcessRewardEvaluator.math_shepherd_estimation(rollouts, ground_truth="answer_A")
    assert soft == 0.75  # 3 out of 4
    assert hard == 1.0

    soft_zero, hard_zero = ProcessRewardEvaluator.math_shepherd_estimation(rollouts, ground_truth="answer_Z")
    assert soft_zero == 0.0
    assert hard_zero == 0.0


# ==========================================
# PART 4: Event Horizon Pruner Tests
# ==========================================

def test_reward_hacking_detector():
    pruner = EventHorizonPruner()
    hacked, reason = pruner.check_reward_hacking("Let us carefully verify this 100% rigorous step")
    assert hacked is True
    assert "Sycophantic" in reason

    hacked_split, reason_split = pruner.check_reward_hacking("x = x")
    assert hacked_split is True
    assert "Step-Splitting" in reason_split

    clean, _ = pruner.check_reward_hacking("Derive tidal gradient dF/dr = -2GMm/r^3")
    assert clean is False


def test_horizon_pruner_trajectory_severing():
    pruner = EventHorizonPruner(tau_horizon=0.40, hacking_penalty_factor=0.25)
    steps = [
        "Step 1: Compute metric tensor g_mu_nu",
        "Step 2: Obviously, by trivial inspection this is 100% rigorous", # Hacked! 0.80 * 0.25 = 0.20 < 0.40
        "Step 3: Calculate geodesic trajectory",
    ]
    scores = [0.95, 0.80, 0.90]

    pruned_steps, adjusted_scores, alerts = pruner.prune_trajectory(steps, scores)
    # The trajectory must be severed at Step 2
    assert len(pruned_steps) == 1
    assert pruned_steps[0] == steps[0]
    assert len(alerts) >= 2  # penalty alert and severed alert
    assert any(a["action"] == "EVENT_HORIZON_SEVERED" for a in alerts)
