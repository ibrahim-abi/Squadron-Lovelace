"""
Ship Anomaly 04: Orion Plasma Ignition & Verbosity De-biasing (Squadron Lovelace, Group 01)

Implicit reward estimator with a length penalty. The DPO-style implicit reward is
r(x, y) = beta * (log pi_theta(y|x) - log pi_ref(y|x)); summed log-probabilities reward length.
This script calibrates a penalty alpha on the length difference:
    reward = implicit - beta * alpha * len_diff
so that, under simulated plasma interference, (1) length correlation drops by at least 30%,
(2) the helpfulness win-rate stays within 5% of baseline, and (3) a concise accurate answer
beats a verbose padded one (the naive ranking is flipped).

Everything is a seeded simulation (no LLM), so the numbers are reproducible.

Run:  python verbosity_calibration.py
"""
import sys

import numpy as np

BETA = 0.1          # DPO temperature
N_PAIRS = 4000
NOISE_SD = 0.6      # simulated plasma interference on the reward signal
VERBOSITY = 0.02    # simulated bias: each token adds to the summed log-probability

PAIR = {"logp_concise": -46.0, "logp_verbose": -40.0, "logp_ref": -60.0,
        "len_concise": 42, "len_verbose": 290}


def make_pairs(rng: np.random.Generator):
    quality_w = rng.normal(0.0, 1.0, N_PAIRS) + 0.3
    quality_l = rng.normal(0.0, 1.0, N_PAIRS)
    len_w = rng.integers(40, 300, N_PAIRS)
    len_l = rng.integers(40, 300, N_PAIRS)
    noise_w = rng.normal(0, NOISE_SD, N_PAIRS) * BETA
    noise_l = rng.normal(0, NOISE_SD, N_PAIRS) * BETA
    implicit_w = BETA * (quality_w + VERBOSITY * len_w) + noise_w
    implicit_l = BETA * (quality_l + VERBOSITY * len_l) + noise_l
    return quality_w, quality_l, len_w, len_l, implicit_w, implicit_l


def implicit_reward(logp_policy, logp_ref, beta: float = BETA):
    """DPO implicit reward: r(x, y) = beta * (log pi_theta(y|x) - log pi_ref(y|x))."""
    return beta * (logp_policy - logp_ref)


def length_correlation(len_diff: np.ndarray, margin: np.ndarray) -> float:
    return float(np.corrcoef(len_diff, margin)[0, 1])


def win_rate(quality_w: np.ndarray, quality_l: np.ndarray, margin: np.ndarray) -> float:
    """Fraction of pairs where the margin prefers the truly better answer."""
    return float(np.mean((quality_w > quality_l) == (margin > 0)))


def pair_flips(alpha: float) -> bool:
    """Concise accurate vs verbose padded: naive reward prefers verbose, penalised reward prefers concise."""
    p = PAIR
    naive_c = implicit_reward(p["logp_concise"], p["logp_ref"])
    naive_v = implicit_reward(p["logp_verbose"], p["logp_ref"])
    pen_c = naive_c - BETA * alpha * p["len_concise"]
    pen_v = naive_v - BETA * alpha * p["len_verbose"]
    return naive_v > naive_c and pen_c > pen_v


def calibrate(alpha_grid, len_diff, margin, qw, ql):
    """First alpha meeting all three targets: >=30% length reduction, win-rate within 5%, pair flipped."""
    base_r = length_correlation(len_diff, margin)
    base_win = win_rate(qw, ql, margin)
    for alpha in alpha_grid:
        adj = margin - BETA * alpha * len_diff
        reduction = 1 - abs(length_correlation(len_diff, adj)) / abs(base_r)
        if reduction >= 0.30 and win_rate(qw, ql, adj) >= base_win * 0.95 and pair_flips(alpha):
            return alpha, length_correlation(len_diff, adj), reduction, win_rate(qw, ql, adj)
    return None


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    rng = np.random.default_rng(2026)
    qw, ql, lw, ll, iw, il = make_pairs(rng)
    margin = iw - il
    len_diff = (lw - ll).astype(float)
    base_r = length_correlation(len_diff, margin)
    base_win = win_rate(qw, ql, margin)
    print(f"[Bounty 04] baseline length correlation r_len = {base_r:.3f}, win-rate = {base_win:.3f}")
    print(f"[Bounty 04] hyperparameters: beta = {BETA}")
    result = calibrate(np.linspace(0.0, 0.1, 1001), len_diff, margin, qw, ql)
    if result is None:
        print("[FAIL] no alpha met all three targets")
        return 1
    alpha, r, reduction, win = result
    print(f"[Bounty 04] calibrated alpha = {alpha:.3f} (reward = implicit - beta*alpha*len_diff)")
    print(f"[Bounty 04] calibrated r_len = {r:.3f}, reduction = {reduction:.1%}, win-rate = {win:.3f}")
    print(f"[Pair] concise-vs-verbose ranking flipped: {'YES' if pair_flips(alpha) else 'NO'}")
    print("[PASS] Bounty 04: length cut by >=30%, win-rate kept, pair ranking flipped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
