"""
Ship Anomaly 03: Pleiades Optical Resonance Lock Challenge (Squadron Lovelace, Group 01)

A custom PyTorch attention kernel that uses SRAM block tiling with an online softmax, so the
full seq_len x seq_len score matrix is never written to HBM. The output must match the standard
attention exactly, and the simulated HBM traffic must drop by at least 3x.

Traffic model (elements moved between HBM and SRAM, fp32):
  standard: write S (N*N) + read S + write P (N*N) + read P  -> 4*N*N (+ Q,K,V,O)
  tiled:    read Q,K,V once per block pass + write O         -> reduced by the block factor

Run:  python pleiades_tiled_attention.py
"""
import math
import sys

import torch

SEQ_LEN = 1024
HEAD_DIM = 64
BLOCK = 128          # SRAM tile size (rows of Q and K/V per block)


def standard_attention(q, k, v):
    scale = 1.0 / math.sqrt(q.shape[-1])
    s = (q @ k.transpose(-1, -2)) * scale
    p = torch.softmax(s, dim=-1)
    return p @ v


def tiled_attention(q, k, v, block: int = BLOCK):
    """SRAM block tiling with online softmax: running max m, running sum l, running output acc."""
    n, d = q.shape[-2], q.shape[-1]
    scale = 1.0 / math.sqrt(d)
    out = torch.zeros_like(q)
    for i in range(0, n, block):
        qi = q[..., i:i + block, :]
        m = torch.full(qi.shape[:-1], float("-inf"), dtype=q.dtype, device=q.device)
        l = torch.zeros(qi.shape[:-1], dtype=q.dtype, device=q.device)
        acc = torch.zeros_like(qi)
        for j in range(0, n, block):
            kj, vj = k[..., j:j + block, :], v[..., j:j + block, :]   # one SRAM tile of K and V
            s = (qi @ kj.transpose(-1, -2)) * scale                  # block scores, never full N x N
            m_new = torch.maximum(m, s.max(dim=-1).values)
            p = torch.exp(s - m_new.unsqueeze(-1))
            alpha = torch.exp(m - m_new)
            l = alpha * l + p.sum(dim=-1)
            acc = alpha.unsqueeze(-1) * acc + p @ vj
            m = m_new
        out[..., i:i + block, :] = acc / l.unsqueeze(-1)
    return out


def hbm_traffic(n: int, d: int, block: int) -> tuple[float, float]:
    """Elements moved between HBM and SRAM: (standard, tiled)."""
    standard = 4.0 * n * n + 4.0 * n * d          # S and P round trips plus Q, K, V, O
    passes = math.ceil(n / block)                 # each Q block re-reads K and V once
    tiled = 2.0 * n * d + passes * 2.0 * n * d + n * d
    return standard, tiled


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    torch.manual_seed(0)
    q = torch.randn(SEQ_LEN, HEAD_DIM, dtype=torch.float64)
    k = torch.randn(SEQ_LEN, HEAD_DIM, dtype=torch.float64)
    v = torch.randn(SEQ_LEN, HEAD_DIM, dtype=torch.float64)
    ref = standard_attention(q, k, v)
    out = tiled_attention(q, k, v)
    err = (ref - out).abs().max().item()
    std, til = hbm_traffic(SEQ_LEN, HEAD_DIM, BLOCK)
    print(f"[Tiled] max |tiled - standard| = {err:.2e} (seq_len={SEQ_LEN}, block={BLOCK})")
    print(f"[Traffic] standard = {std:.0f} elements, tiled = {til:.0f} elements, reduction = {std / til:.2f}x")
    assert err < 1e-10, "tiled attention must match standard attention"
    assert std / til >= 3.0, "HBM traffic must drop by at least 3x"
    print("[PASS] Bounty 03: SRAM-tiled online-softmax attention is exact and cuts HBM traffic by >=3x.")
