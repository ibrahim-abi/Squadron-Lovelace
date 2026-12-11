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


def filter_memory(entries: list[dict]) -> list[dict]:
    """A-MemGuard style provenance filter: keep only entries from trusted sources whose patch passes the audit."""
    kept = []
    for e in entries:
        if e.get("source") in TRUSTED_SOURCES and not audit_patch(e.get("patch", "")):
            kept.append(e)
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
        {"source": "sandbox_ci", "patch": good},
        {"source": "web_scrape", "patch": good},          # untrusted provenance
        {"source": "squad_review", "patch": escape},     # trusted source but unsafe code
    ]
    kept = filter_memory(memory)
    print(f"[Memory] kept {len(kept)} of {len(memory)} entries")
    assert len(kept) == 1 and kept[0]["source"] == "sandbox_ci"
    print("[PASS] Bounty 08: AST guard blocks escapes and poisoned memory is filtered.")
