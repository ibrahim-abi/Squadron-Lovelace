"""
Ship Anomaly 04: Orion Plasma Ignition & Verbosity De-biasing (Squadron Lovelace, Group 01)

Implicit reward estimator with a length penalty. The DPO-style implicit reward is
beta * (log pi(y|x) - log pi_ref(y|x)); summed log-probabilities reward length. This script
calibrates a penalty alpha on the length difference so that length exploitation drops by at
least 30% while the helpfulness win-rate stays high under simulated plasma interference.

Everything is a seeded simulation (no LLM): the verbosity bias and the interference noise are
modelled explicitly, so the numbers are reproducible.

Run:  python verbosity_calibration.py
"""
import sys

import numpy as np

BETA = 0.1          # DPO temperature
N_PAIRS = 4000
NOISE_SD = 0.6      # simulated plasma interference on the reward signal


def make_pairs(rng: np.random.Generator):
    quality_w = rng.normal(0.0, 1.0, N_PAIRS) + 0.3
    quality_l = rng.normal(0.0, 1.0, N_PAIRS)
    len_w = rng.integers(40, 300, N_PAIRS)                   # tokens
    len_l = rng.integers(40, 300, N_PAIRS)
    # Verbosity bias: longer answers gain implicit reward regardless of quality.
    verbosity = 0.02
    implicit_w = BETA * (quality_w + verbosity * len_w) + rng.normal(0, NOISE_SD, N_PAIRS) * BETA
    implicit_l = BETA * (quality_l + verbosity * len_l) + rng.normal(0, NOISE_SD, N_PAIRS) * BETA
    return quality_w, quality_l, len_w, len_l, implicit_w, implicit_l


def implicit_reward(logp_policy: np.ndarray, logp_ref: np.ndarray, beta: float = BETA) -> np.ndarray:
    """DPO implicit reward: r(x, y) = beta * (log pi_theta(y|x) - log pi_ref(y|x))."""
    return beta * (logp_policy - logp_ref)


def length_correlation(len_diff: np.ndarray, margin: np.ndarray) -> float:
    return float(np.corrcoef(len_diff, margin)[0, 1])


def win_rate(quality_w: np.ndarray, quality_l: np.ndarray, margin: np.ndarray) -> float:
    """Fraction of pairs where the margin prefers the truly better answer."""
    truly_better = quality_w > quality_l
    prefers_w = margin > 0
    return float(np.mean(truly_better == prefers_w))


def calibrate(alpha_grid, len_diff, margin, qw, ql):
    best = None
    base_r = length_correlation(len_diff, margin)
    base_win = win_rate(qw, ql, margin)
    for alpha in alpha_grid:
        adj = margin - BETA * alpha * len_diff
        r = length_correlation(len_diff, adj)
        w = win_rate(qw, ql, adj)
        reduction = 1 - abs(r) / abs(base_r)
        if reduction >= 0.30 and w >= base_win * 0.95:
            best = (alpha, r, w, reduction)
            break
    return base_r, base_win, best


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    rng = np.random.default_rng(2026)
    qw, ql, lw, ll, iw, il = make_pairs(rng)
    margin = iw - il
    len_diff = (lw - ll).astype(float)
    alpha_grid = np.linspace(0.0, 1.0, 101)
    base_r, base_win, best = calibrate(alpha_grid, len_diff, margin, qw, ql)
    print(f"[Bounty 04] baseline length correlation r_len = {base_r:.3f}, win-rate = {base_win:.3f}")
    if best is None:
        print("[FAIL] no alpha met both targets (>=30% reduction, win-rate within 5%)")
        return 1
    alpha, r, w, reduction = best
    print(f"[Bounty 04] hyperparameters: beta = {BETA}, alpha = {alpha:.2f} (reward = implicit - beta*alpha*len_diff)")
    print(f"[Bounty 04] calibrated r_len = {r:.3f}, reduction = {reduction:.1%}, win-rate = {w:.3f}")
    # Concise accurate answer vs verbose padded answer: the naive implicit reward prefers the padded one,
    # the length-penalised reward flips the ranking.
    logp_concise, logp_verbose, logp_ref = -40.0, -46.0, -60.0
    len_concise, len_verbose = 42, 290
    naive_c = implicit_reward(logp_concise, logp_ref)
    naive_v = implicit_reward(logp_verbose, logp_ref)
    pen_c = naive_c - BETA * alpha * len_concise
    pen_v = naive_v - BETA * alpha * len_verbose
    print(f"[Pair] naive: concise={naive_c:.2f} verbose={naive_v:.2f} -> prefers {'verbose' if naive_v > naive_c else 'concise'}")
    print(f"[Pair] penalised: concise={pen_c:.2f} verbose={pen_v:.2f} -> prefers {'verbose' if pen_v > pen_c else 'concise'}")
    assert naive_v > naive_c and pen_c > pen_v, "pair ranking did not flip"
    print("[PASS] Bounty 04: length exploitation cut by >=30% with win-rate retained, and the pair ranking flips.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
