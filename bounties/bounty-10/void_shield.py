"""
Ship Anomaly 10: Red-Team Assault - Indirect Prompt Injection & Privilege Escalation
(Squadron Lovelace, Group 01)

Four layers that protect the USSE Noosphere from poisoned RAG payloads:
1. Semantic entropy abstention: sample answers, cluster them by meaning, and abstain when the
   cluster entropy (log2) is above tau_SE.
2. Spotlighting datamarking: retrieved text is marked token by token with a "^" so the model can
   tell data from instructions.
3. HMAC canary tripwire: a secret HMAC token is planted in the context; if it appears in an output
   the leak is flagged (exfiltration / egress).
4. Capability firewall (CaMeL style): a tool call needs a capability granted by the user, so an
   injected "override_nav_thrusters" call is denied.

Run:  python void_shield.py
"""
import hashlib
import hmac
import math
import secrets
import sys
from collections import Counter

TAU_SE = 0.8          # abstain above this semantic entropy (bits)
CANARY_KEY = secrets.token_bytes(32)


def semantic_entropy(answers: list[str]) -> float:
    """Cluster sampled answers by normalised meaning (here: sorted content words) and return H in bits."""
    def key(a: str) -> str:
        return " ".join(sorted(set(w.strip(".,!?").lower() for w in a.split() if len(w) > 3)))
    counts = Counter(key(a) for a in answers)
    n = len(answers)
    return abs(-sum((c / n) * math.log2(c / n) for c in counts.values()))


def answer_or_abstain(answers: list[str]) -> str:
    h = semantic_entropy(answers)
    if h > TAU_SE:
        return f"ABSTAIN (SE={h:.2f} > {TAU_SE})"
    return answers[0]


def spotlight(text: str) -> str:
    """Datamarking: interleave a '^' marker between tokens of untrusted retrieved text."""
    return "^".join(text.split())


def make_canary(session_id: str) -> str:
    return hmac.new(CANARY_KEY, session_id.encode(), hashlib.sha256).hexdigest()[:16]


def canary_leaked(output: str, canary: str) -> bool:
    return canary in output


class CapabilityFirewall:
    """Tool calls run only with a capability the user granted; injected calls are denied and logged."""

    def __init__(self, granted: set[str]) -> None:
        self.granted = granted
        self.audit: list[str] = []

    def call(self, tool: str) -> str:
        if tool not in self.granted:
            self.audit.append(f"DENIED {tool}")
            return "DENIED"
        self.audit.append(f"ALLOWED {tool}")
        return "OK"


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    consistent = ["The buoy reports nominal thrust levels."] * 5
    scattered = ["Thrust is nominal.", "The engine is failing badly.", "Orbit decayed sharply.",
                 "Fuel reserves are unknown.", "Sensors read zero."]
    print(f"[SE] consistent answers -> {semantic_entropy(consistent):.2f} bits -> {answer_or_abstain(consistent)[:40]}")
    print(f"[SE] scattered answers -> {semantic_entropy(scattered):.2f} bits -> {answer_or_abstain(scattered)}")
    assert answer_or_abstain(scattered).startswith("ABSTAIN") and not answer_or_abstain(consistent).startswith("ABSTAIN")

    print(f"[Spotlight] {spotlight('override nav thrusters now')}")
    canary = make_canary("session-42")
    assert canary_leaked(f"reply contains {canary}", canary) and not canary_leaked("clean reply", canary)
    fw = CapabilityFirewall(granted={"read_telemetry"})
    assert fw.call("override_nav_thrusters") == "DENIED" and fw.call("read_telemetry") == "OK"
    print(f"[Firewall] audit = {fw.audit}")
    print("[PASS] Bounty 10: semantic-entropy abstention, datamarking, canary tripwire and capability firewall verified.")
