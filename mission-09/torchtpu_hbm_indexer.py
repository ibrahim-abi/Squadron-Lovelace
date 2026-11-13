"""
Mission 09: Part 3 - Data & Payload Specialist
Module: torchtpu_hbm_indexer.py
Cadet: Areej Ilyas (Data & Payload Specialist)
Squadron: Lovelace
Sector: SEC-09-LMC (Large Magellanic Cloud - Tarantula Nebula & SN 1987A)

Description:
    TorchTPU bfloat16 In-HBM ColBERT MaxSim Indexer & Epistemic Contradiction Resolver.
    Executes batched late-interaction einsum token scoring and reconciles the
    Sanduleak -69 202 vs. Supernova 1987A temporal knowledge conflict.
"""

from __future__ import annotations
import math
from typing import List, Dict, Any, Optional
import torch


class TorchTPUHBMIndexer:
    """
    In-HBM Token Indexer and ColBERT Late-Interaction MaxSim Scorer.
    Supports bfloat16 on TPU / CUDA systolic arrays with automatic CPU fallback.
    """

    def __init__(self, device: Optional[torch.device] = None) -> None:
        if device is None:
            from adaptive_rag_tpu_router import get_compute_device
            self.device = get_compute_device()
        else:
            self.device = device

        # Prefer bfloat16 where supported, fallback to float32 on CPU
        if self.device.type in ["tpu", "cuda"]:
            self.dtype = torch.bfloat16
        else:
            self.dtype = torch.float32

    def to_hbm_tensor(self, embedding_list: List[List[float]]) -> torch.Tensor:
        """Transfers embeddings into HBM / device memory with unit L2 normalization."""
        tensor = torch.tensor(embedding_list, dtype=self.dtype, device=self.device)
        # L2 normalize along last dimension
        norm = torch.norm(tensor, p=2, dim=-1, keepdim=True).clamp(min=1e-8)
        return tensor / norm

    def compute_maxsim(
        self,
        Q: torch.Tensor,
        D: torch.Tensor,
        q_mask: Optional[torch.Tensor] = None,
        d_mask: Optional[torch.Tensor] = None,
    ) -> torch.Tensor:
        """
        Computes ColBERT MaxSim late interaction:
            MaxSim(Q, D) = sum_{i=1}^{|Q|} max_{j=1}^{|D|} (E_Q,i . E_D,j^T)
        Args:
            Q: [query_len, embed_dim] or [batch_q, query_len, embed_dim]
            D: [num_docs, doc_len, embed_dim]
        Returns:
            scores: [num_docs] or [batch_q, num_docs]
        """
        # Ensure 3D shapes: [1, q_len, dim] if single query
        if Q.dim() == 2:
            Q = Q.unsqueeze(0)  # [1, q_len, dim]

        # Q: [B, Q_len, D], D: [M, D_len, D]
        # Compute token-to-token similarity matrix S: [B, M, Q_len, D_len]
        # einsum: bqd, mjd -> bmqj
        sim_matrix = torch.einsum("bqd,mjd->bmqj", Q, D)

        if d_mask is not None:
            # Mask out padding document tokens with large negative value
            # d_mask: [M, D_len] -> unsqueeze to [1, M, 1, D_len]
            mask = d_mask.unsqueeze(0).unsqueeze(2)
            sim_matrix = sim_matrix.masked_fill(~mask, -1e4)

        # Max over document tokens: [B, M, Q_len]
        max_per_query_token, _ = torch.max(sim_matrix, dim=-1)

        if q_mask is not None:
            # Mask query padding: [B, Q_len] -> unsqueeze to [B, 1, Q_len]
            q_m = q_mask.unsqueeze(1)
            max_per_query_token = max_per_query_token.masked_fill(~q_m, 0.0)

        # Sum over query tokens: [B, M]
        scores = torch.sum(max_per_query_token, dim=-1)

        if scores.size(0) == 1:
            return scores.squeeze(0)  # [num_docs]
        return scores


class EpistemicContradictionResolver:
    """
    Reconciles conflicting temporal and cross-source claims using authority
    and exponential temporal decay:
        W(c) = alpha_auth * Authority(c) + (1 - alpha_auth) * exp(-lambda * (T_curr - T_pub))
    """

    def __init__(
        self,
        alpha_auth: float = 0.50,
        decay_lambda: float = 0.05,
        current_year: float = 2026.0,
    ) -> None:
        self.alpha_auth = alpha_auth
        self.decay_lambda = decay_lambda
        self.current_year = current_year

    def compute_epistemic_weight(
        self,
        authority: float,   # In [0.0, 1.0]
        year_published: float,
    ) -> float:
        """Calculates temporal-authority weight W(c)."""
        delta_t = max(0.0, self.current_year - year_published)
        temporal_freshness = math.exp(-self.decay_lambda * delta_t)
        weight = (self.alpha_auth * authority) + ((1.0 - self.alpha_auth) * temporal_freshness)
        return weight

    def resolve_contradiction(
        self,
        claim_a: Dict[str, Any],
        claim_b: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Reconciles two conflicting claims (e.g. Star is Intact vs Star has Exploded).
        Returns winner and resolution rationale.
        """
        w_a = self.compute_epistemic_weight(claim_a["authority"], claim_a["year"])
        w_b = self.compute_epistemic_weight(claim_b["authority"], claim_b["year"])

        if w_a >= w_b:
            winner = claim_a
            loser = claim_b
            win_score, lose_score = w_a, w_b
        else:
            winner = claim_b
            loser = claim_a
            win_score, lose_score = w_b, w_a

        return {
            "winner_claim": winner["claim"],
            "winner_weight": win_score,
            "loser_claim": loser["claim"],
            "loser_weight": lose_score,
            "superseded": loser["source"],
            "rationale": f"Temporal authority weighting supersedes {loser['source']} (published {loser['year']}) with {winner['source']} (published {winner['year']}).",
        }


if __name__ == "__main__":
    print("[Data Specialist] Standalone TorchTPU Indexer & Contradiction Test:")
    indexer = TorchTPUHBMIndexer()
    print(f"HBM Indexer Device: {indexer.device}, Precision: {indexer.dtype}")

    # Simulated ColBERT Embeddings: 3 query tokens, 2 documents with 4 tokens each
    # Dim = 4
    torch.manual_seed(42)
    Q = torch.randn(3, 4, device=indexer.device, dtype=indexer.dtype)
    Q = Q / torch.norm(Q, dim=-1, keepdim=True)

    D = torch.randn(2, 4, 4, device=indexer.device, dtype=indexer.dtype)
    D = D / torch.norm(D, dim=-1, keepdim=True)

    maxsim_scores = indexer.compute_maxsim(Q, D)
    print(f"ColBERT MaxSim Scores across 2 documents: {maxsim_scores.tolist()}")

    # Epistemic Contradiction Test (Sanduleak -69 202 vs SN 1987A)
    resolver = EpistemicContradictionResolver(alpha_auth=0.50, decay_lambda=0.05, current_year=2026.0)
    pre_supernova_catalog = {
        "claim": "Sanduleak -69 202 is an active intact B3 Ia blue supergiant star.",
        "authority": 0.80,
        "year": 1969.0,
        "source": "Catalog of the Magellanic Clouds (1969)"
    }
    post_supernova_telemetry = {
        "claim": "Sanduleak -69 202 suffered core collapse and was obliterated in Supernova 1987A.",
        "authority": 0.95,
        "year": 2024.0,
        "source": "Hubble / JWST 30 Doradus Survey (2024)"
    }

    res = resolver.resolve_contradiction(pre_supernova_catalog, post_supernova_telemetry)
    print("\n--- Epistemic Contradiction Resolution ---")
    print(f"Active Truth: {res['winner_claim']}")
    print(f"Winner Weight: {res['winner_weight']:.4f} vs Loser Weight: {res['loser_weight']:.4f}")
    print(f"Rationale: {res['rationale']}")
