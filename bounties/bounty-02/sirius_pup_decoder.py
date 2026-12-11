"""
Ship Anomaly 02: Sirius Pup Subspace Decoder Challenge (Squadron Lovelace, Group 01)

Strategy: send a 7-word response that carries Lovelace's objection (machines only do what they are
ordered to do) through the noisy Sirius-B subspace channel. The message repeats its core ("machines only order") as a
repetition code, which the Mission 2 encoder keeps within 7 words. The strategy reuses the Mission 2
transmitter (ChannelEncoder, redundancy repetition code) and the NoisyChannel with mandatory noise.

Each run reports the frame, the message entropy H (log2 math) and the core-concept recovery under noise.

Run:  python sirius_pup_decoder.py
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SIM = HERE.parent.parent / "mission-02" / "04_fst_noisy_simulator.py"

spec = importlib.util.spec_from_file_location("fst_noisy", SIM)
fst = importlib.util.module_from_spec(spec)
sys.modules["fst_noisy"] = fst
spec.loader.exec_module(fst)

MESSAGE = "Machines only order. Machines only order."
CORE = {"machines", "only", "order"}
TRIALS = 400


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    encoder = fst.ChannelEncoder(max_words=7, redundancy=True)
    sent = encoder.encode(MESSAGE)
    assert len(sent) <= 7, f"strategy must fit in 7 words, got {len(sent)}"

    concept_ok = 0
    for seed in range(TRIALS):
        channel = fst.NoisyChannel(noise_tokens=1, seed=seed)
        received, _ = channel.transmit(sent)
        decoded = [w.lower().strip(".,;:!?") for w in fst.decode(received) if w is not None]
        if CORE <= set(decoded):
            concept_ok += 1
    retention = concept_ok / TRIALS

    import math
    print(f"[Bounty 02] sent ({len(sent)} words, one transmission frame): {' '.join(sent)}")
    h = fst.shannon_entropy(sent)
    print(f"[Bounty 02] message entropy H = {h:.3f} bits/word (log2 of the word distribution, math check {math.log2(len(set(sent))):.3f} max)")
    print(f"[Bounty 02] noise: 1 mandatory token per turn, {TRIALS} trials")
    print(f"[Bounty 02] core-concept recovery (machines, only, order): {retention:.3f}")
    ok = len(sent) <= 7 and retention >= 0.95
    print("[PASS] Bounty 02 strategy verified." if ok else "[FAIL] Bounty 02 retention below 0.95")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
