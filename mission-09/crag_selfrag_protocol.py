"""
Mission 09: Part 2 - Communications & Protocol Officer
Module: crag_selfrag_protocol.py
Cadet: Anas Asif Hussain Shaik (Communications & Protocol Officer)
Squadron: Lovelace
Sector: SEC-09-LMC (Large Magellanic Cloud - Tarantula Nebula & SN 1987A)

Description:
    Corrective RAG (CRAG) Tri-Band Action Evaluator & Self-RAG Reflection Critique Scorer.
    Purifies retrieved documents into atomic sentence strips and scores generation beams
    over special reflection tokens ([ISREL], [ISSUP], [ISUSE]).
"""

from __future__ import annotations
import math
import re
from typing import List, Dict, Any, Tuple, Optional


class CRAGEvaluator:
    """
    Corrective RAG (CRAG) Tri-Band Confidence Evaluator:
    - CORRECT (max s_i >= 0.72): Decompose & strip-filter local documents.
    - AMBIGUOUS (0.38 <= max s_i < 0.72): Combine filtered local strips with relay reformulation.
    - INCORRECT (max s_i < 0.38): Discard local context and execute external LMC relay search.
    """

    def __init__(self, alpha_upper: float = 0.72, alpha_lower: float = 0.38) -> None:
        self.alpha_upper = alpha_upper
        self.alpha_lower = alpha_lower

    def evaluate_and_action(
        self,
        query: str,
        retrieved_chunks: List[Tuple[str, float]],
    ) -> Dict[str, Any]:
        """
        Determines the corrective action based on highest chunk retrieval score.
        """
        if not retrieved_chunks:
            max_score = 0.0
            best_chunk = ""
        else:
            best_chunk, max_score = max(retrieved_chunks, key=lambda c: c[1])

        if max_score >= self.alpha_upper:
            action = "CORRECT"
            directive = "Decompose and strip-filter local chunks into atomic evidence."
        elif max_score >= self.alpha_lower:
            action = "AMBIGUOUS"
            directive = "Retain filtered local strips and trigger external LMC Relay query reformulation."
        else:
            action = "INCORRECT"
            directive = "Discard local chunks as noise; execute dedicated Tarantula Relay search."

        return {
            "query": query,
            "max_confidence": max_score,
            "best_chunk": best_chunk,
            "action": action,
            "directive": directive,
        }

    @staticmethod
    def decompose_and_filter_strips(
        doc_text: str,
        query: str,
        threshold: float = 0.25,
    ) -> List[str]:
        """
        Splits retrieved document into atomic sentence strips and filters out noise
        using lexical keyword overlap against the query.
        """
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", doc_text) if s.strip()]
        query_terms = set(re.findall(r"\w+", query.lower()))

        filtered_strips: List[str] = []
        for sentence in sentences:
            sentence_terms = set(re.findall(r"\w+", sentence.lower()))
            if not sentence_terms or not query_terms:
                continue

            overlap = len(query_terms.intersection(sentence_terms))
            score = overlap / float(len(query_terms))

            if score >= threshold:
                filtered_strips.append(sentence)

        return filtered_strips if filtered_strips else sentences[:1]


class SelfRAGCritiqueScorer:
    """
    Ranks generation candidate beams using Self-RAG reflection token critiques:
        Score(y) = log P(y | x, D) + w_rel * S([ISREL]) + w_sup * S([ISSUP]) + w_use * S([ISUSE])
    """

    def __init__(
        self,
        w_rel: float = 1.0,
        w_sup: float = 1.0,
        w_use: float = 0.5,
    ) -> None:
        self.w_rel = w_rel
        self.w_sup = w_sup
        self.w_use = w_use

    def score_candidate_beam(
        self,
        candidate_text: str,
        log_prob: float,
        is_relevant: float,   # S([ISREL]) in [0.0, 1.0]
        is_supported: float,  # S([ISSUP]) in [0.0, 1.0]
        is_useful: float,     # S([ISUSE]) in [1.0, 5.0] normalized to [0.0, 1.0]
    ) -> Dict[str, Any]:
        """
        Computes the composite Self-RAG score for a candidate generation beam.
        """
        normalized_use = is_useful / 5.0 if is_useful > 1.0 else is_useful

        composite_score = (
            log_prob
            + (self.w_rel * is_relevant)
            + (self.w_sup * is_supported)
            + (self.w_use * normalized_use)
        )

        return {
            "candidate": candidate_text,
            "log_prob": log_prob,
            "is_rel": is_relevant,
            "is_sup": is_supported,
            "is_use": normalized_use,
            "composite_score": composite_score,
        }


if __name__ == "__main__":
    print("[Communications Officer] Standalone CRAG & Self-RAG Test:")
    crag = CRAGEvaluator(alpha_upper=0.72, alpha_lower=0.38)

    sample_chunks = [
        ("Sanduleak -69 202 was a B3 Ia blue supergiant star located in the Tarantula Nebula.", 0.85),
        ("Supernova 1987A occurred on 23 February 1987 in the outskirts of 30 Doradus.", 0.90),
        ("Irrelevant sensor telemetry: battery charge level is at 98 percent.", 0.15),
    ]

    query = "What was the progenitor star of Supernova 1987A in the Tarantula Nebula?"
    decision = crag.evaluate_and_action(query, sample_chunks)
    print(f"CRAG Decision: {decision['action']} (Max Score: {decision['max_confidence']:.2f})")
    print(f"Directive: {decision['directive']}")

    # Sentence Strip Filtering
    raw_doc = (
        "Sanduleak -69 202 was identified as the progenitor star of Supernova 1987A. "
        "Standard galley food rations were stocked on deck 4. "
        "The blue supergiant exploded when its core collapsed, releasing 1e46 joules of neutrinos. "
        "Bridge temperature remained constant at 21 degrees."
    )
    purified = CRAGEvaluator.decompose_and_filter_strips(raw_doc, query, threshold=0.25)
    print(f"\nPurified Evidence Strips ({len(purified)} of 4 retained):")
    for s in purified:
        print(f"  - {s}")

    # Self-RAG Beam Scoring
    scorer = SelfRAGCritiqueScorer()
    beam = scorer.score_candidate_beam(
        candidate_text="Sanduleak -69 202 collapsed into Supernova 1987A.",
        log_prob=-0.45,
        is_relevant=1.0,
        is_supported=0.95,
        is_useful=4.8,
    )
    print(f"\nSelf-RAG Candidate Beam Score: {beam['composite_score']:.4f}")
