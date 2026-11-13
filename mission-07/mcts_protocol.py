"""
Mission 07: Part 2 - Communications & Protocol Officer
Module: mcts_protocol.py
Cadet: Anas Asif Hussain Shaik (Communications & Protocol Officer)
Squadron: Lovelace
Sector: SEC-07-SGR (Sagittarius A* Event Horizon)

Description:
    4-Phase Monte Carlo Tree Search (MCTS) & PUCT Engine guided by LLM policy priors.
"""

from __future__ import annotations
import math
from typing import List, Optional, Tuple, Callable, Dict, Any


class MCTSNode:
    """Represents a search state in the Monte Carlo Tree Search."""

    def __init__(
        self,
        state: str,
        prior_prob: float = 1.0,
        parent: Optional[MCTSNode] = None,
    ) -> None:
        self.state: str = state
        self.prior_prob: float = prior_prob
        self.parent: Optional[MCTSNode] = parent
        self.children: List[MCTSNode] = []
        self.visit_count: int = 0
        self.value_sum: float = 0.0

    @property
    def q_value(self) -> float:
        """Exploitation term Q(s, a) = W(s, a) / N(s, a)."""
        if self.visit_count == 0:
            return 0.0
        return self.value_sum / self.visit_count

    def puct_score(self, c_puct: float = 1.414) -> float:
        """
        Calculates PUCT score:
            PUCT(s, a) = Q(s, a) + c_puct * P(a|s) * sqrt(N(s)) / (1 + N(s, a))
        where N(s) is parent visit count and N(s, a) is current node visit count.
        """
        q = self.q_value
        parent_visits = self.parent.visit_count if self.parent is not None else 1
        n_parent = max(1, parent_visits)
        u = c_puct * self.prior_prob * (math.sqrt(n_parent) / (1.0 + self.visit_count))
        return q + u

    def select_best_child(self, c_puct: float = 1.414) -> MCTSNode:
        """Select child with maximum PUCT score."""
        if not self.children:
            raise ValueError("Cannot select best child from a childless node.")
        return max(self.children, key=lambda child: child.puct_score(c_puct))

    def is_leaf(self) -> bool:
        """A leaf node has not yet been expanded into children."""
        return len(self.children) == 0

    def get_trajectory(self) -> List[str]:
        """Reconstruct the sequence of reasoning states from root to this node."""
        path: List[str] = []
        curr: Optional[MCTSNode] = self
        while curr is not None:
            path.append(curr.state)
            curr = curr.parent
        return list(reversed(path))


class MCTSProtocolEngine:
    """Engine executing the 4 canonical MCTS phases with PUCT selection."""

    def __init__(self, c_puct: float = 1.414) -> None:
        self.c_puct = c_puct

    def select_leaf(self, root: MCTSNode) -> MCTSNode:
        """
        Phase 1: Selection.
        Traverses tree from root using PUCT until reaching an unexpanded leaf node.
        """
        curr = root
        while not curr.is_leaf():
            curr = curr.select_best_child(self.c_puct)
        return curr

    def expand(
        self,
        node: MCTSNode,
        candidate_priors: List[Tuple[str, float]],
    ) -> List[MCTSNode]:
        """
        Phase 2: Expansion.
        Instantiates child MCTSNode objects for each (thought_state, prior_prob) candidate.
        """
        if node.children:
            return node.children

        for thought_state, prior in candidate_priors:
            child = MCTSNode(state=thought_state, prior_prob=prior, parent=node)
            node.children.append(child)
        return node.children

    def simulate_rollout(
        self,
        node: MCTSNode,
        rollout_evaluator: Callable[[MCTSNode], float],
    ) -> float:
        """
        Phase 3: Simulation / Value Estimation.
        Evaluates the newly expanded node using a PRM or rollout evaluator in [0, 1].
        """
        reward = rollout_evaluator(node)
        # Clamp reward to [0.0, 1.0]
        return max(0.0, min(1.0, float(reward)))

    def backpropagate(self, node: MCTSNode, reward: float) -> None:
        """
        Phase 4: Backpropagation.
        Traverses upward from node to root, updating N and W.
        """
        curr: Optional[MCTSNode] = node
        while curr is not None:
            curr.visit_count += 1
            curr.value_sum += reward
            curr = curr.parent

    def run_search(
        self,
        root: MCTSNode,
        iterations: int,
        candidate_generator: Callable[[MCTSNode], List[Tuple[str, float]]],
        rollout_evaluator: Callable[[MCTSNode], float],
    ) -> MCTSNode:
        """
        Runs MCTS for a specified number of iterations and returns the most visited child.
        """
        for _ in range(iterations):
            # Phase 1: Selection
            leaf = self.select_leaf(root)

            # Phase 2: Expansion (if unvisited or leaf)
            if leaf.visit_count > 0 or leaf == root:
                candidates = candidate_generator(leaf)
                if candidates:
                    children = self.expand(leaf, candidates)
                    leaf = children[0]  # evaluate the first child

            # Phase 3: Simulation
            reward = self.simulate_rollout(leaf, rollout_evaluator)

            # Phase 4: Backpropagation
            self.backpropagate(leaf, reward)

        if not root.children:
            return root

        # Return child with highest visit count (most robust decision)
        return max(root.children, key=lambda c: c.visit_count)


if __name__ == "__main__":
    print("[Communications Officer] Standalone MCTS Protocol Test:")
    root = MCTSNode(state="Subsystem 07 Ingress: Telemetry link at event horizon")
    engine = MCTSProtocolEngine(c_puct=1.414)

    def mock_candidates(node: MCTSNode) -> List[Tuple[str, float]]:
        return [
            (f"{node.state} -> Align phased array with pulsar beacon", 0.6),
            (f"{node.state} -> Route through relativistic shadow", 0.1),
            (f"{node.state} -> Standard dipole broadcast", 0.3),
        ]

    def mock_evaluator(node: MCTSNode) -> float:
        if "pulsar beacon" in node.state:
            return 0.95
        elif "relativistic shadow" in node.state:
            return 0.15
        return 0.50

    best_action_node = engine.run_search(
        root=root,
        iterations=30,
        candidate_generator=mock_candidates,
        rollout_evaluator=mock_evaluator,
    )
    print(f"MCTS Selected Node: {best_action_node.state}")
    print(f"Visits: {best_action_node.visit_count}, Q-value: {best_action_node.q_value:.4f}")
