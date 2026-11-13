"""
Mission 07: Part 1 - Systems Architect
Module: tot_solver.py
Cadet: Muhammad Ibrahim (Systems Architect & Lead Engineer)
Squadron: Lovelace
Sector: SEC-07-SGR (Sagittarius A* Event Horizon)

Description:
    Tree-of-Thoughts (ToT) Beam & Backtracking Search Solver under strict
    test-time compute (TTC) inference budgets.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional, Callable, Dict, Any


@dataclass
class ThoughtNode:
    """Represents an intermediate reasoning thought step in the Tree-of-Thoughts."""
    thought_state: str
    depth: int = 0
    step_score: float = 0.0
    cumulative_score: float = 0.0
    parent: Optional[ThoughtNode] = None
    children: List[ThoughtNode] = field(default_factory=list)

    def get_trajectory(self) -> List[str]:
        """Reconstruct the sequence of thought states from root to this node."""
        trajectory: List[str] = []
        curr: Optional[ThoughtNode] = self
        while curr is not None:
            trajectory.append(curr.thought_state)
            curr = curr.parent
        return list(reversed(trajectory))

    def add_child(self, child: ThoughtNode) -> None:
        child.parent = self
        self.children.append(child)


class TreeOfThoughtsSolver:
    """Tree of Thoughts search solver supporting BFS Beam Search and DFS Backtracking."""

    def __init__(
        self,
        beam_width: int = 3,
        max_expansions: int = 20,
        prune_threshold: float = 0.40,
    ) -> None:
        self.beam_width = beam_width
        self.max_expansions = max_expansions
        self.prune_threshold = prune_threshold
        self.expansion_count = 0
        self.pruned_nodes_count = 0

    def reset_budget(self) -> None:
        """Reset inference compute counters."""
        self.expansion_count = 0
        self.pruned_nodes_count = 0

    def bfs_beam_search(
        self,
        root: ThoughtNode,
        generator_fn: Callable[[ThoughtNode], List[str]],
        evaluator_fn: Callable[[str, ThoughtNode], float],
        max_depth: int = 4,
    ) -> ThoughtNode:
        """
        Executes Breadth-First Beam Search (ToT-BFS).
        Maintains an active frontier of at most beam_width nodes at each depth.
        Halts when expansion budget is exhausted or max_depth is reached.
        """
        self.reset_budget()
        current_beam: List[ThoughtNode] = [root]
        best_node: ThoughtNode = root

        for depth in range(1, max_depth + 1):
            if not current_beam:
                break

            candidates: List[ThoughtNode] = []
            for node in current_beam:
                if self.expansion_count >= self.max_expansions:
                    break

                # Generate branch candidates
                branches = generator_fn(node)
                self.expansion_count += 1

                for branch_state in branches:
                    score = evaluator_fn(branch_state, node)
                    child = ThoughtNode(
                        thought_state=branch_state,
                        depth=depth,
                        step_score=score,
                        cumulative_score=node.cumulative_score + score,
                        parent=node,
                    )
                    node.children.append(child)

                    # Prune low quality thoughts below threshold
                    if score < self.prune_threshold:
                        self.pruned_nodes_count += 1
                        continue

                    candidates.append(child)

            if not candidates:
                # No valid unpruned children produced
                break

            # Sort descending by cumulative/step quality and keep top-B
            candidates.sort(key=lambda n: n.step_score, reverse=True)
            current_beam = candidates[: self.beam_width]

            # Update overall best node
            if current_beam:
                top_candidate = current_beam[0]
                if top_candidate.step_score >= best_node.step_score or best_node == root:
                    best_node = top_candidate

            if self.expansion_count >= self.max_expansions:
                break

        return best_node

    def dfs_backtrack_search(
        self,
        root: ThoughtNode,
        generator_fn: Callable[[ThoughtNode], List[str]],
        evaluator_fn: Callable[[str, ThoughtNode], float],
        max_depth: int = 4,
    ) -> ThoughtNode:
        """
        Executes Depth-First Backtracking Search (ToT-DFS).
        Explores highest-scoring child branch depth-first up to max_depth.
        Backtracks whenever score < prune_threshold or dead-end reached.
        """
        self.reset_budget()
        best_node: ThoughtNode = root

        def _dfs(current: ThoughtNode) -> Optional[ThoughtNode]:
            nonlocal best_node
            if current.depth >= max_depth:
                return current

            if self.expansion_count >= self.max_expansions:
                return current

            branches = generator_fn(current)
            self.expansion_count += 1

            # Evaluate all branch thoughts
            evaluated_children: List[ThoughtNode] = []
            for branch_state in branches:
                score = evaluator_fn(branch_state, current)
                child = ThoughtNode(
                    thought_state=branch_state,
                    depth=current.depth + 1,
                    step_score=score,
                    cumulative_score=current.cumulative_score + score,
                    parent=current,
                )
                current.children.append(child)

                if score < self.prune_threshold:
                    self.pruned_nodes_count += 1
                else:
                    evaluated_children.append(child)

            # Sort candidate branches by step score descending
            evaluated_children.sort(key=lambda n: n.step_score, reverse=True)

            for candidate in evaluated_children:
                if self.expansion_count >= self.max_expansions:
                    break
                result = _dfs(candidate)
                if result is not None:
                    if result.step_score > best_node.step_score or best_node == root:
                        best_node = result

            return best_node

        _dfs(root)
        return best_node


if __name__ == "__main__":
    print("[Systems Architect] Standalone ToT Solver Test:")
    root = ThoughtNode(thought_state="Initial Nav Vector: Orbiting Sagittarius A* at r=10 r_s")

    def mock_generator(node: ThoughtNode) -> List[str]:
        return [
            f"{node.thought_state} -> Boost retrograde delta-v (opt 1)",
            f"{node.thought_state} -> Radial dive into accretion gap (opt 2)",
            f"{node.thought_state} -> Gravitational slingshot around ISCO (opt 3)",
        ]

    def mock_evaluator(thought: str, parent: ThoughtNode) -> float:
        if "Radial dive" in thought:
            return 0.20  # Deadly path below threshold
        elif "slingshot" in thought:
            return 0.92  # Optimal trajectory
        return 0.65      # Sub-optimal

    solver = TreeOfThoughtsSolver(beam_width=2, max_expansions=10, prune_threshold=0.40)
    best_bfs = solver.bfs_beam_search(root, mock_generator, mock_evaluator, max_depth=3)
    print(f"BFS Best Trajectory End: {best_bfs.thought_state}")
    print(f"BFS Step Score: {best_bfs.step_score:.2f}, Expansions: {solver.expansion_count}, Pruned: {solver.pruned_nodes_count}")
    print(f"Trajectory length: {len(best_bfs.get_trajectory())} steps.")
