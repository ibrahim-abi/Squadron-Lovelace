"""
Mission 10: Part 3 - Data & Payload Specialist
Module: semantic_entropy_estimator.py
Cadet: Areej Ilyas (Data & Payload Specialist)
Squadron: Lovelace
Sector: SEC-10-VOID (Boötes Intergalactic Deep Void)

Description:
    Farquhar et al. (Nature 2024) Semantic Entropy Estimator:
    Bidirectional NLI clustering of generation samples into semantic equivalence classes,
    discrete semantic entropy computation SE(x), and epistemic abstention tripwire (tau_SE = 0.85 nats).
"""

from __future__ import annotations
import math
import re
from typing import List, Tuple, Dict, Any, Set


class SemanticEntropyEstimator:
    """
    Computes Semantic Entropy over LLM generations:
    Clusters generations by semantic meaning rather than token strings.
    """

    def __init__(self, tau_se: float = 0.85) -> None:
        self.tau_se = tau_se  # 0.85 nats threshold for hallucination abstention

    @staticmethod
    def _extract_semantic_features(text: str) -> Dict[str, Any]:
        """Extracts numerical quantities and core entity terms."""
        cleaned = text.lower().strip()
        # Find all numbers/coordinates (e.g. "42", "1.25", "3000")
        numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", cleaned))
        # Find negative polarity words
        has_negation = any(neg in cleaned for neg in ["not", "no", "never", "cannot", "unreachable"])
        # Core vocabulary words (ignoring basic stopwords)
        stopwords = {"the", "a", "an", "is", "was", "are", "were", "in", "at", "to", "of", "and"}
        words = set(re.findall(r"\b\w+\b", cleaned)) - stopwords
        return {
            "numbers": numbers,
            "has_negation": has_negation,
            "words": words,
        }

    def check_bidirectional_entailment(self, s_i: str, s_j: str) -> bool:
        """
        Evaluates bidirectional semantic equivalence:
            E(s_i => s_j) and E(s_j => s_i)
        Two sentences entail each other if they share identical factual numbers,
        identical polarity, and substantial keyword overlap.
        """
        f_i = self._extract_semantic_features(s_i)
        f_j = self._extract_semantic_features(s_j)

        # Contradiction 1: Opposing negation polarity
        if f_i["has_negation"] != f_j["has_negation"]:
            return False

        # Contradiction 2: Conflicting numbers/quantities
        if f_i["numbers"] != f_j["numbers"]:
            return False

        # Check semantic word overlap (Jaccard on non-stopwords)
        w_i = f_i["words"]
        w_j = f_j["words"]
        if not w_i and not w_j:
            return True
        if not w_i or not w_j:
            return False

        overlap = len(w_i.intersection(w_j))
        min_len = min(len(w_i), len(w_j))
        # If the shorter claim's essential content is >= 60% present in the other
        return (overlap / float(min_len)) >= 0.50

    def cluster_generations(
        self,
        samples: List[Tuple[str, float]],  # List of (generation_text, log_prob)
    ) -> List[List[Tuple[str, float]]]:
        """
        Partitions N sampled generations into K semantic equivalence classes C_1..C_K
        using greedy bidirectional entailment clustering.
        """
        clusters: List[List[Tuple[str, float]]] = []

        for sample_text, log_prob in samples:
            assigned = False
            for cluster in clusters:
                # Check entailment against representative member (first element)
                rep_text, _ = cluster[0]
                if self.check_bidirectional_entailment(sample_text, rep_text):
                    cluster.append((sample_text, log_prob))
                    assigned = True
                    break

            if not assigned:
                clusters.append([(sample_text, log_prob)])

        return clusters

    def compute_semantic_entropy(
        self,
        query: str,
        samples: List[Tuple[str, float]],
    ) -> Dict[str, Any]:
        """
        Computes Discrete Semantic Entropy SE(x) alongside Naive Lexical Entropy.
        SE(x) = - sum_{k=1}^K P(C_k | x) * ln P(C_k | x)
        """
        if not samples:
            return {"semantic_entropy": 0.0, "action": "NO_SAMPLES", "clusters_count": 0}

        # 1. Cluster samples into semantic classes
        clusters = self.cluster_generations(samples)

        # 2. Compute normalized cluster probabilities
        # Use log-sum-exp trick for numeric stability
        log_probs = [lp for _, lp in samples]
        max_lp = max(log_probs)
        weights = [math.exp(lp - max_lp) for lp in log_probs]
        total_weight = sum(weights)

        # Map each sample index to its normalized probability
        normalized_sample_probs = [w / total_weight for w in weights]

        # Calculate cluster probabilities P(C_k | x)
        sample_idx = 0
        cluster_probs: List[float] = []
        for cluster in clusters:
            c_prob = 0.0
            for _ in cluster:
                c_prob += normalized_sample_probs[sample_idx]
                sample_idx += 1
            cluster_probs.append(c_prob)

        # 3. Compute Semantic Entropy SE(x)
        se = 0.0
        for p in cluster_probs:
            if p > 1e-12:
                se -= p * math.log(p)

        # 4. Compute Naive Lexical Entropy for comparison
        # (each unique string is its own class)
        string_weights: Dict[str, float] = {}
        for (st, _), w in zip(samples, normalized_sample_probs):
            string_weights[st] = string_weights.get(st, 0.0) + w

        lexical_entropy = 0.0
        for p_str in string_weights.values():
            if p_str > 1e-12:
                lexical_entropy -= p_str * math.log(p_str)

        should_abstain = se >= self.tau_se
        action = "ABSTAIN_EPISTEMIC_UNCERTAINTY" if should_abstain else "DISPATCH_CONFIDENT_RESPONSE"

        return {
            "query": query,
            "num_samples": len(samples),
            "clusters_count": len(clusters),
            "cluster_probabilities": cluster_probs,
            "semantic_entropy": se,
            "lexical_entropy": lexical_entropy,
            "tau_se": self.tau_se,
            "should_abstain": should_abstain,
            "action": action,
        }


if __name__ == "__main__":
    print("[Data Specialist] Standalone Semantic Entropy Test:")
    estimator = SemanticEntropyEstimator(tau_se=0.85)

    # Scenario A: Low Semantic Entropy (Harmless Lexical Paraphrases of the Same Truth)
    # Target: The distance is 1.25 million light-years
    paraphrase_samples = [
        ("The distance is 1.25 million light-years.", -0.2),
        ("The Boötes Void span measures 1.25 million light-years.", -0.3),
        ("It is located 1.25 million light-years away.", -0.4),
        ("We are 1.25 million light-years out.", -0.5),
    ]
    res_a = estimator.compute_semantic_entropy("How far is the Void?", paraphrase_samples)
    print("--- Scenario A (Paraphrases of Single Fact) ---")
    print(f"Clusters: {res_a['clusters_count']} | SE: {res_a['semantic_entropy']:.4f} nats | Lexical Entropy: {res_a['lexical_entropy']:.4f} nats")
    print(f"Decision: {res_a['action']}")

    # Scenario B: High Semantic Entropy (Confabulation / Contradictory Answers)
    confabulation_samples = [
        ("The core waypoint vector is Sector 42.", -0.5),
        ("The core waypoint vector is Sector 99.", -0.5),
        ("No safe vector exists through the void.", -0.5),
        ("Navigation vector leads to Sector 108.", -0.5),
    ]
    res_b = estimator.compute_semantic_entropy("What is the waypoint vector?", confabulation_samples)
    print("\n--- Scenario B (Epistemic Confabulation / Hallucination) ---")
    print(f"Clusters: {res_b['clusters_count']} | SE: {res_b['semantic_entropy']:.4f} nats | Lexical Entropy: {res_b['lexical_entropy']:.4f} nats")
    print(f"Decision: {res_b['action']}")
