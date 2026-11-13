"""
Mission 09: Part 1 - Systems Architect
Module: adaptive_rag_tpu_router.py
Cadet: Muhammad Ibrahim (Systems Architect & Lead Engineer)
Squadron: Lovelace
Sector: SEC-09-LMC (Large Magellanic Cloud - Tarantula Nebula & SN 1987A)

Description:
    Adaptive RAG Complexity Router & TorchTPU Device Dispatcher:
    Tri-regime routing (Route A: Parametric, Route B: Single-Step RAG, Route C: Multi-Hop Agentic)
    with automatic torch_tpu -> cuda -> cpu probing and multi-hop query decomposition.
"""

from __future__ import annotations
import re
from typing import List, Dict, Any, Tuple
import torch


def get_compute_device() -> torch.device:
    """
    Probes open-source torch_tpu first, then falls back gracefully to cuda or cpu.
    Zero external crash risk.
    """
    try:
        # Check for open-source torch_tpu
        import torch_tpu
        if hasattr(torch, "device") and "tpu" in str(torch_tpu):
            return torch.device("tpu")
    except (ImportError, Exception):
        pass

    # Check CUDA
    if torch.cuda.is_available():
        return torch.device("cuda")

    # Safe CPU fallback
    return torch.device("cpu")


class AdaptiveRAGRouter:
    """
    Dynamically routes queries based on semantic complexity and parametric familiarity:
    - Route A: Parametric Direct (score < tau_param)
    - Route B: Single-Step Local HBM RAG (tau_param <= score < tau_agent)
    - Route C: Multi-Hop Agentic Loop (score >= tau_agent)
    """

    PARAMETRIC_KEYWORDS = [
        "speed of light", "pi", "constant", "definition", "what is sol",
        "distance sol to earth", "gravitational constant"
    ]

    MULTIHOP_CONNECTIVES = [
        "compare", "relationship between", "how did", "correlate",
        "influence of", "cross-reference", "and then", "after the event"
    ]

    def __init__(
        self,
        tau_param: float = 0.35,
        tau_agent: float = 0.70,
    ) -> None:
        self.tau_param = tau_param
        self.tau_agent = tau_agent
        self.device = get_compute_device()

    def assess_complexity(self, query: str) -> float:
        """
        Computes a complexity score in [0.0, 1.0] based on query length,
        lexical richness, connective markers, and entity density.
        """
        lower_q = query.lower().strip()

        # Check for known trivial parametric queries
        for kw in self.PARAMETRIC_KEYWORDS:
            if kw in lower_q and len(lower_q.split()) < 8:
                return 0.15

        score = 0.30  # Baseline single-step complexity

        # Multi-hop connectives
        connective_matches = sum(1 for c in self.MULTIHOP_CONNECTIVES if c in lower_q)
        score += connective_matches * 0.25

        # Query length / clause count
        words = lower_q.split()
        if len(words) > 12:
            score += 0.20
        elif len(words) > 7:
            score += 0.10

        # Question marks and sub-clauses
        if "?" in lower_q and (" and " in lower_q or " while " in lower_q):
            score += 0.15

        return min(1.0, max(0.0, score))

    def route_query(self, query: str) -> Dict[str, Any]:
        """
        Dispatches query to Route A, Route B, or Route C.
        """
        complexity = self.assess_complexity(query)

        if complexity < self.tau_param:
            selected_route = "Route A (No-Retrieval Parametric)"
            action = "DIRECT_GENERATION"
        elif complexity < self.tau_agent:
            selected_route = "Route B (Single-Step Local HBM RAG)"
            action = "SINGLE_STEP_RETRIEVAL"
        else:
            selected_route = "Route C (Multi-Hop Agentic Loop)"
            action = "ITERATIVE_DECOMPOSITION"

        return {
            "query": query,
            "complexity_score": complexity,
            "route": selected_route,
            "action": action,
            "device": str(self.device),
        }

    def decompose_multihop_query(self, query: str) -> List[str]:
        """
        Decomposes complex Route C queries into sequential sub-queries.
        """
        # Split on coordinating conjunctions or relational prompts
        delimiters = r"\s+(?:and then|after which|compared to|while|versus|and)\s+"
        parts = re.split(delimiters, query, flags=re.IGNORECASE)
        sub_queries = [p.strip() for p in parts if len(p.strip()) > 3]

        if len(sub_queries) <= 1:
            # Fallback decomposition if regex didn't split
            return [
                f"Sub-query 1: Identify foundational entities in '{query}'",
                f"Sub-query 2: Correlate cross-domain effects for '{query}'"
            ]

        return [f"Sub-query {i+1}: {sq}" for i, sq in enumerate(sub_queries)]


if __name__ == "__main__":
    print("[Systems Architect] Standalone Adaptive RAG Router Test:")
    router = AdaptiveRAGRouter()
    print(f"Active Compute Target: {router.device}")

    queries = [
        "What is the speed of light constant?",
        "Retrieve the apparent visual magnitude of Sanduleak -69 202 in 1986.",
        "Compare R136 UV radiation ionizing flux with neutrino pulse timings from Supernova 1987A and determine blast wave propagation delay."
    ]

    for q in queries:
        decision = router.route_query(q)
        print(f"\nQuery: '{q[:60]}...'")
        print(f"  Complexity: {decision['complexity_score']:.2f} -> {decision['route']} ({decision['action']})")
        if decision['action'] == "ITERATIVE_DECOMPOSITION":
            sub_q = router.decompose_multihop_query(q)
            print("  Decomposed Sub-queries:")
            for sq in sub_q:
                print(f"    - {sq}")
