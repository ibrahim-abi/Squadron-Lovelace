"""
Mission 08: Part 3 - Data & Payload Specialist
Module: memgpt_pager.py
Cadet: Areej Ilyas (Data & Payload Specialist)
Squadron: Lovelace
Sector: SEC-08-CYG (Cygnus X-1 & Veil Nebula)

Description:
    MemGPT Virtual Context Pager (OS-style context management):
    Core memory management, FIFO queue with tau_warn (0.70) pressure interrupts,
    and Generative Agents tri-factor retrieval scoring S(m, q).
"""

from __future__ import annotations
import math
import time
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple


@dataclass
class ArchivalMemoryNode:
    """Represents a long-term archival memory unit."""
    id: int
    content: str
    importance: float                 # I(m) in [1.0, 10.0]
    embedding: List[float]            # e_m vector
    last_accessed_hours: float        # Delta t(m) hours since last access
    created_at: float = field(default_factory=time.time)


class MemGPTPager:
    """
    OS-inspired Hierarchical Virtual Context Pager:
    - Core Memory: High-priority, persistent system & user persona state.
    - FIFO Context Queue: Sliding active conversation buffer.
    - Archival Store: External vector memory indexed by tri-factor scoring.
    """

    def __init__(
        self,
        token_budget: int = 1000,
        tau_warn: float = 0.70,
        gamma_decay: float = 0.99,
        alpha_rec: float = 1.0,
        alpha_imp: float = 1.0,
        alpha_rel: float = 1.0,
    ) -> None:
        self.token_budget = token_budget
        self.tau_warn = tau_warn
        self.gamma_decay = gamma_decay
        self.alpha_rec = alpha_rec
        self.alpha_imp = alpha_imp
        self.alpha_rel = alpha_rel

        self.core_memory: Dict[str, str] = {}
        self.fifo_queue: List[str] = []
        self.archival_store: List[ArchivalMemoryNode] = []
        self.archival_counter = 0
        self.pressure_alerts: List[str] = []

    def _estimate_tokens(self, text: str) -> int:
        """Heuristic estimation: approximately 1 token per 4 characters or 0.75 words."""
        return max(1, len(text.split()) + len(text) // 16)

    def current_token_usage(self) -> int:
        """Computes current token occupancy across core memory and FIFO queue."""
        tokens = sum(self._estimate_tokens(f"{k}: {v}") for k, v in self.core_memory.items())
        tokens += sum(self._estimate_tokens(msg) for msg in self.fifo_queue)
        return tokens

    def core_memory_append(self, key: str, value: str) -> None:
        """Appends information to a core memory field."""
        if key in self.core_memory:
            self.core_memory[key] += f"; {value}"
        else:
            self.core_memory[key] = value

    def core_memory_replace(self, key: str, old_val: str, new_val: str) -> bool:
        """Replaces a targeted substring inside core memory."""
        if key in self.core_memory and old_val in self.core_memory[key]:
            self.core_memory[key] = self.core_memory[key].replace(old_val, new_val)
            return True
        return False

    def check_memory_pressure(self) -> bool:
        """
        Monitors active token utilization.
        If usage / budget >= tau_warn (0.70), raises an interrupt and flushes
        the oldest 50% of the FIFO queue into archival memory.
        """
        usage = self.current_token_usage()
        ratio = usage / float(self.token_budget)

        if ratio >= self.tau_warn:
            alert = (
                f"[INTERRUPT] Memory pressure warning: {usage}/{self.token_budget} "
                f"tokens ({ratio*100:.1f}%) exceeds threshold ({self.tau_warn*100:.0f}%). "
                f"Flushing oldest 50% FIFO buffer to archival storage."
            )
            self.pressure_alerts.append(alert)

            # Flush oldest 50% of fifo_queue
            flush_count = max(1, len(self.fifo_queue) // 2)
            flushed_messages = self.fifo_queue[:flush_count]
            self.fifo_queue = self.fifo_queue[flush_count:]

            # Consolidate into an archival node
            consolidated_text = " [SUMMARY FLUSH]: " + " | ".join(flushed_messages)
            # Default mock unit vector for flushed summary
            self.archival_memory_insert(
                content=consolidated_text,
                importance=7.0,
                embedding=[0.5, 0.5, 0.5, 0.5],
                last_accessed_hours=0.0,
            )
            return True

        return False

    def archival_memory_insert(
        self,
        content: str,
        importance: float,
        embedding: List[float],
        last_accessed_hours: float = 0.0,
    ) -> ArchivalMemoryNode:
        """Inserts a memory item into external archival storage."""
        self.archival_counter += 1
        node = ArchivalMemoryNode(
            id=self.archival_counter,
            content=content,
            importance=max(1.0, min(10.0, float(importance))),
            embedding=embedding,
            last_accessed_hours=last_accessed_hours,
        )
        self.archival_store.append(node)
        return node

    @staticmethod
    def _cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
        """Computes cosine similarity between two vectors."""
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)

    def score_memory(
        self,
        node: ArchivalMemoryNode,
        query_embedding: List[float],
    ) -> float:
        """
        Park et al. (2023) Tri-Factor Retrieval Function:
            S(m, q) = alpha_rec * gamma^(Delta t(m))
                    + alpha_imp * (I(m) / 10)
                    + alpha_rel * cos_sim(e_m, e_q)
        """
        # Recency
        recency = math.pow(self.gamma_decay, node.last_accessed_hours)
        # Importance (normalized to [0, 1])
        importance = node.importance / 10.0
        # Relevance
        relevance = self._cosine_similarity(node.embedding, query_embedding)

        score = (
            self.alpha_rec * recency
            + self.alpha_imp * importance
            + self.alpha_rel * relevance
        )
        return score

    def archival_memory_search(
        self,
        query_embedding: List[float],
        top_k: int = 3,
    ) -> List[Tuple[ArchivalMemoryNode, float]]:
        """Ranks archival memories by tri-factor score and returns top-k matches."""
        scored = [
            (node, self.score_memory(node, query_embedding))
            for node in self.archival_store
        ]
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k]


if __name__ == "__main__":
    print("[Data Specialist] Standalone MemGPT Pager Test:")
    pager = MemGPTPager(token_budget=100, tau_warn=0.70)
    pager.core_memory_append("Persona", "AURA Autonomous Stellar Nav AI")
    pager.core_memory_append("Status", "Cygnus X-1 Ingress Active")

    # Add messages to trigger memory pressure
    for i in range(12):
        pager.fifo_queue.append(f"Telemetry log packet {i}: Relativistic flux measurement reading = {1000 + i * 50} keV.")
        pager.check_memory_pressure()

    print(f"Active Token Usage: {pager.current_token_usage()}/{pager.token_budget}")
    print(f"FIFO Queue Items Remaining: {len(pager.fifo_queue)}")
    print(f"Archival Nodes Created: {len(pager.archival_store)}")
    print(f"Pressure Alerts: {pager.pressure_alerts}")

    # Test Tri-Factor Search
    q_emb = [1.0, 0.0, 0.0, 0.0]
    pager.archival_memory_insert("Relativistic jet burst event", importance=9.5, embedding=[0.95, 0.1, 0.0, 0.0], last_accessed_hours=1.0)
    pager.archival_memory_insert("Routine galley status ping", importance=1.5, embedding=[0.1, 0.9, 0.0, 0.0], last_accessed_hours=24.0)

    results = pager.archival_memory_search(q_emb, top_k=2)
    print("\nArchival Search Top Matches:")
    for node, score in results:
        print(f"  Score: {score:.4f} | Node #{node.id}: {node.content} (Imp: {node.importance}, Hours: {node.last_accessed_hours})")
