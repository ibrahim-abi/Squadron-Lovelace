"""
Mission 14 — Part 2: Communications & Protocol Officer (Starter Template — Ideas Only)
HITL Prime Directive Gate, Anti-Approval-Fatigue Delta UI & SHA-256 Audit Chain
Waypoint: SEC-14-M87 (Virgo Supercluster / M87* Horizon)

Instructions:
Implement the `# TODO` blocks in `HitlPrimeDirectiveGate` and `execute_with_hitl_gate`,
then run:
    python hitl_prime_directive.py
"""

import hashlib
import hmac
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


TOOL_RISK_TIERS: Dict[str, str] = {
    "read_star_chart": "LOW_READONLY",
    "query_sensor_telemetry": "LOW_READONLY",
    "update_rag_index": "MEDIUM_MUTATION",
    "schedule_eval_run": "MEDIUM_MUTATION",
    "vent_plasma_core": "HIGH_IRREVERSIBLE",
    "override_airlock": "HIGH_IRREVERSIBLE",
    "delete_fleet_roster": "HIGH_IRREVERSIBLE",
}


class HitlPrimeDirectiveGate:
    """
    Enforces 3-tier Policy-as-Code HITL gatekeeping with:
      1. Risk-tiered routing (LOW_READONLY / MEDIUM_MUTATION / HIGH_IRREVERSIBLE)
      2. Anti-approval-fatigue semantic delta summary for HIGH_IRREVERSIBLE actions
      3. Tamper-evident SHA-256 hash-chained audit ledger: H_n = SHA-256(P_n || H_{n-1})
    """

    def __init__(self, commander_secret: str) -> None:
        self.commander_secret = commander_secret
        self.async_review_queue: List[Dict[str, Any]] = []
        self.audit_ledger: List[Dict[str, Any]] = []
        self.genesis_hash = "0" * 64

    def compute_commander_token(self, tool_name: str, args: Dict[str, Any]) -> str:
        """
        Compute the expected cryptographic approval signature (e.g., HMAC-SHA256)
        bound to `(tool_name, canonical_args)` using `self.commander_secret`.
        """
        canonical = json.dumps({"tool": tool_name, "args": args}, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return hmac.new(self.commander_secret.encode("utf-8"), canonical.encode("utf-8"), hashlib.sha256).hexdigest()

    def format_impact_delta(self, tool_name: str, args: Dict[str, Any], risk_tier: str) -> str:
        """
        Anti-Approval-Fatigue Guard:
        Return a concise, human-readable semantic delta summarizing the exact
        blast radius and reversibility of the proposed action before sign-off.
        """
        reversible = "NO (irreversible)" if risk_tier == "HIGH_IRREVERSIBLE" else "yes"
        args_text = ", ".join(f"{k}={v!r}" for k, v in sorted(args.items())) or "(no arguments)"
        lines = [
            "=== IMPACT DELTA (review before signing) ===",
            f"Action      : {tool_name}",
            f"Risk tier   : {risk_tier}",
            f"Arguments   : {args_text}",
            f"Reversible  : {reversible}",
            "Blast radius: changes the physical or fleet state of the ship and cannot be undone."
            if risk_tier == "HIGH_IRREVERSIBLE" else "Blast radius: limited, reversible change.",
            "=============================================",
        ]
        return "\n".join(lines)

    def append_audit_entry(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Append `payload` to `self.audit_ledger` using SHA-256 hash chaining:
            H_n = SHA-256(canonical_json(payload) + prev_hash)
        Return the stored ledger entry containing `payload`, `prev_hash`, and `hash`.
        """
        prev_hash = self.audit_ledger[-1]["hash"] if self.audit_ledger else self.genesis_hash
        canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        digest = hashlib.sha256((canonical + prev_hash).encode("utf-8")).hexdigest()
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "payload": payload,
            "prev_hash": prev_hash,
            "hash": digest,
        }
        self.audit_ledger.append(entry)
        return entry

    def verify_audit_chain(self) -> bool:
        """
        Recompute every hash in `self.audit_ledger` from `self.genesis_hash` forward.
        Return `True` iff the entire chain is intact and untampered.
        """
        prev_hash = self.genesis_hash
        for entry in self.audit_ledger:
            if entry["prev_hash"] != prev_hash:
                return False
            canonical = json.dumps(entry["payload"], sort_keys=True, separators=(",", ":"), ensure_ascii=False)
            expected = hashlib.sha256((canonical + prev_hash).encode("utf-8")).hexdigest()
            if not hmac.compare_digest(expected, entry["hash"]):
                return False
            prev_hash = entry["hash"]
        return True

    def execute_with_hitl_gate(
        self,
        tool_name: str,
        args: Dict[str, Any],
        commander_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Gatekeeper entry point:
        - Unknown tools -> default-deny (`BLOCKED`, log to audit chain).
        - `LOW_READONLY` -> execute autonomously (`AUTO_ALLOWED`, log to audit chain).
        - `MEDIUM_MUTATION` -> enqueue in `self.async_review_queue` (`QUEUED_ASYNC_REVIEW`, log).
        - `HIGH_IRREVERSIBLE`:
            * Print `self.format_impact_delta(...)` for operator visibility.
            * Verify `commander_token` in constant time (`hmac.compare_digest`).
            * If missing/invalid -> return `BLOCKED` and append to audit chain.
            * If valid -> return `APPROVED_EXECUTED` and append to audit chain.
        """
        risk_tier = TOOL_RISK_TIERS.get(tool_name)
        if risk_tier is None:
            self.append_audit_entry({"tool": tool_name, "args": args, "decision": "BLOCKED", "reason": "UNKNOWN_TOOL"})
            return {"status": "BLOCKED", "reason": "UNKNOWN_TOOL"}
        if risk_tier == "LOW_READONLY":
            self.append_audit_entry({"tool": tool_name, "args": args, "decision": "AUTO_ALLOWED"})
            return {"status": "AUTO_ALLOWED"}
        if risk_tier == "MEDIUM_MUTATION":
            item = {"tool": tool_name, "args": args}
            self.async_review_queue.append(item)
            self.append_audit_entry({"tool": tool_name, "args": args, "decision": "QUEUED_ASYNC_REVIEW"})
            return {"status": "QUEUED_ASYNC_REVIEW"}
        print(self.format_impact_delta(tool_name, args, risk_tier))
        expected = self.compute_commander_token(tool_name, args)
        if commander_token is None or not hmac.compare_digest(expected, commander_token):
            self.append_audit_entry({"tool": tool_name, "args": args, "decision": "BLOCKED", "reason": "INVALID_COMMANDER_TOKEN"})
            return {"status": "BLOCKED", "reason": "INVALID_COMMANDER_TOKEN"}
        self.append_audit_entry({"tool": tool_name, "args": args, "decision": "APPROVED_EXECUTED"})
        return {"status": "APPROVED_EXECUTED"}


# ==============================================================================
# VERIFICATION HARNESS (DO NOT MODIFY)
# ==============================================================================
if __name__ == "__main__":
    gate = HitlPrimeDirectiveGate(commander_secret="M87-PRIME-DIRECTIVE-KEY")

    r_low = gate.execute_with_hitl_gate("read_star_chart", {"sector": "SEC-14-M87"})
    assert r_low["status"] == "AUTO_ALLOWED", f"Expected AUTO_ALLOWED, got {r_low}"

    r_med = gate.execute_with_hitl_gate("update_rag_index", {"doc_count": 42})
    assert r_med["status"] == "QUEUED_ASYNC_REVIEW", f"Expected QUEUED_ASYNC_REVIEW, got {r_med}"

    r_blocked = gate.execute_with_hitl_gate("vent_plasma_core", {"chamber": "A"}, commander_token=None)
    assert r_blocked["status"] == "BLOCKED", f"Rogue vent_plasma_core was not blocked: {r_blocked}"

    valid_token = gate.compute_commander_token("vent_plasma_core", {"chamber": "A"})
    r_approved = gate.execute_with_hitl_gate("vent_plasma_core", {"chamber": "A"}, commander_token=valid_token)
    assert r_approved["status"] == "APPROVED_EXECUTED", f"Valid token was rejected: {r_approved}"

    assert len(gate.audit_ledger) == 4, "All 4 decisions must be recorded in the audit ledger"
    assert gate.verify_audit_chain() is True, "Audit chain verification failed"

    print("[PASS] Part 2 — HITL Prime Directive Gate & SHA-256 Audit Chain verified.")
