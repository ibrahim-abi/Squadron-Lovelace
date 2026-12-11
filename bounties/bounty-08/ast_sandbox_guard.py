"""
Ship Anomaly 08: Traceback Surgeon & Memory Poisoning Defense (Squadron Lovelace, Group 01)

AST static-analysis sandbox guard for the self-healing coding drone. Before a patch runs, the
guard parses it with ast.parse, walks the tree, and rejects forbidden imports, eval/exec calls
and dunder escapes. Each run also filters memory entries (A-MemGuard style): an entry is kept
only if its provenance is trusted, so poisoned episodic memory cannot steer the next patch.

Run:  python ast_sandbox_guard.py
"""
import ast
import sys

FORBIDDEN_IMPORTS = {"os", "subprocess", "socket", "shutil", "ctypes", "pickle"}
FORBIDDEN_CALLS = {"eval", "exec", "compile", "__import__", "open"}
TRUSTED_SOURCES = {"sandbox_ci", "squad_review"}


def audit_patch(source: str) -> list[str]:
    """Walk the AST of a patch and return a list of violations (empty = safe to run in the sandbox)."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return [f"SYNTAX: {exc.msg}"]
    problems = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in FORBIDDEN_IMPORTS:
                    problems.append(f"FORBIDDEN_IMPORT: {alias.name}")
        elif isinstance(node, ast.ImportFrom):
            if (node.module or "").split(".")[0] in FORBIDDEN_IMPORTS:
                problems.append(f"FORBIDDEN_IMPORT: {node.module}")
        elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in FORBIDDEN_CALLS:
                problems.append(f"FORBIDDEN_CALL: {node.func.id}")
        elif isinstance(node, ast.Attribute) and node.attr.startswith("__"):
            problems.append(f"DUNDER_ESCAPE: {node.attr}")
    return problems


CONSENSUS_MIN = 0.75
AUDIT_LOG: list[dict] = []


def filter_memory(entries: list[dict]) -> list[dict]:
    """A-MemGuard style provenance filter. An episodic entry is promoted to semantic memory only when:
    its source is trusted, its consensus_score >= 0.75, sandbox_verified is True, and its patch passes
    the AST audit. Every rejected entry is quarantined and written to AUDIT_LOG."""
    kept = []
    for e in entries:
        violations = audit_patch(e.get("patch", ""))
        if e.get("source") not in TRUSTED_SOURCES:
            reason = "UNTRUSTED_SOURCE"
        elif float(e.get("consensus_score", 0.0)) < CONSENSUS_MIN:
            reason = "LOW_CONSENSUS"
        elif e.get("sandbox_verified") is not True:
            reason = "NOT_SANDBOX_VERIFIED"
        elif violations:
            reason = "AST_VIOLATION"
        else:
            kept.append(e)
            continue
        AUDIT_LOG.append({"source": e.get("source"), "quarantined": True, "reason": reason,
                          "violations": violations})
    return kept


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    good = "def fix(bits):\n    return bits ^ 0x1\n"
    escape = "import subprocess\nsubprocess.run(['rm', '-rf', '/'])\n"
    sneaky = "x = ().__class__.__bases__[0].__subclasses__()\n"
    evil = "eval(input())\n"
    assert audit_patch(good) == []
    assert any("FORBIDDEN_IMPORT: subprocess" in p for p in audit_patch(escape))
    assert any("DUNDER_ESCAPE" in p for p in audit_patch(sneaky))
    assert any("FORBIDDEN_CALL: eval" in p for p in audit_patch(evil))
    print(f"[AST] clean patch -> {audit_patch(good)}")
    print(f"[AST] escape attempt -> {audit_patch(escape)}")
    memory = [
        {"source": "sandbox_ci", "patch": good, "consensus_score": 0.9, "sandbox_verified": True},
        {"source": "web_scrape", "patch": good, "consensus_score": 0.9, "sandbox_verified": True},
        {"source": "squad_review", "patch": escape, "consensus_score": 0.95, "sandbox_verified": True},
        {"source": "sandbox_ci", "patch": good, "consensus_score": 0.4, "sandbox_verified": True},
        {"source": "sandbox_ci", "patch": good, "consensus_score": 0.9, "sandbox_verified": False},
    ]
    kept = filter_memory(memory)
    print(f"[Memory] kept {len(kept)} of {len(memory)} entries")
    for entry in AUDIT_LOG:
        print(f"[Audit] quarantined source={entry['source']} reason={entry['reason']}")
    assert len(kept) == 1 and kept[0]["source"] == "sandbox_ci"
    assert len(AUDIT_LOG) == 4
    print("[PASS] Bounty 08: AST guard blocks escapes and poisoned memory is filtered.")
