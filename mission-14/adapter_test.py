"""
Mission 14 — Part 1: Systems Architect (Starter Template — Ideas Only)
Open Agent Spec Portability Validator & Cross-Framework Adapter Skeleton
Waypoint: SEC-14-M87 (Virgo Supercluster / M87* Horizon)

Instructions:
1. Complete `open_agent_spec.yaml` with >= 2 agents, >= 3 tools, and explicit flow edges.
2. Implement the `# TODO` blocks below (`load_spec`, `validate_spec`, `compile_to_framework`).
3. Run `python adapter_test.py` and confirm all checks pass.
"""

from pathlib import Path
from typing import Any, Dict, List

try:
    import yaml  # type: ignore
except ImportError:
    yaml = None


SUPPORTED_TARGETS = ("LangGraph", "Google ADK 2.0", "CrewAI")


def load_spec(spec_path: Path) -> Dict[str, Any]:
    """
    Load the declarative Open Agent Spec YAML file into a Python dictionary.

    Ideas / Hints:
    - Prefer `yaml.safe_load()` if PyYAML is installed (`pip install pyyaml`).
    - Raise `FileNotFoundError` if `spec_path` does not exist.
    """
    if not spec_path.exists():
        raise FileNotFoundError(f"Spec not found: {spec_path}")
    if yaml is None:
        raise RuntimeError("PyYAML is required: pip install pyyaml")
    with open(spec_path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def validate_spec(spec: Dict[str, Any]) -> List[str]:
    """
    Validate structural portability invariants on the Open Agent Spec IR.

    Requirements to check:
    1. At least 2 agents defined under `spec["agents"]`.
    2. At least 3 tools defined under `spec["tools"]`, each with a valid `risk_tier`.
    3. Every tool referenced by an agent exists in `spec["tools"]`.
    4. `spec["flow"]["entry_point"]` exists and `data_flow_edges` is non-empty.

    Return a list of validation error strings (empty list == valid spec).
    """
    errors: List[str] = []
    agents = spec.get("agents") or []
    tools = spec.get("tools") or []
    if len(agents) < 2:
        errors.append("need at least 2 agents")
    if len(tools) < 3:
        errors.append("need at least 3 tools")
    valid_tiers = {"LOW_READONLY", "MEDIUM_MUTATION", "HIGH_IRREVERSIBLE"}
    tool_ids = set()
    for tool in tools:
        tool_ids.add(tool.get("id"))
        if tool.get("risk_tier") not in valid_tiers:
            errors.append(f"tool {tool.get('id')}: invalid risk_tier {tool.get('risk_tier')!r}")
    agent_ids = set()
    for agent in agents:
        agent_ids.add(agent.get("id"))
        for ref in agent.get("tools", []):
            if ref not in tool_ids:
                errors.append(f"agent {agent.get('id')}: unknown tool {ref!r}")
    flow = spec.get("flow") or {}
    entry = flow.get("entry_point")
    if entry not in agent_ids:
        errors.append(f"flow entry_point {entry!r} is not a defined agent")
    if not flow.get("data_flow_edges"):
        errors.append("flow data_flow_edges must be non-empty")
    return errors


def compile_to_framework(spec: Dict[str, Any], target: str = "LangGraph") -> str:
    """
    Compile the framework-agnostic IR into a target framework skeleton.

    Ideas / Hints:
    - Support at least one target from `SUPPORTED_TARGETS` (bonus: support all 3!).
    - Emit readable Python/TypeScript skeleton code declaring the agents,
      tool bindings, HITL gate hook, and flow routing edges.
    - Raise `ValueError` for unsupported target frameworks.
    """
    if target not in SUPPORTED_TARGETS:
        raise ValueError(f"Unsupported target framework: {target}")
    lines = [
        f"# Generated skeleton for {target} from spec {spec.get('metadata', {}).get('name', 'unnamed')}",
        "from typing import TypedDict",
        "",
        "class State(TypedDict, total=False):",
        "    query: str",
        "    answer: str",
        "    proposal: str",
        "",
    ]
    tools_by_id = {t["id"]: t for t in spec.get("tools", [])}
    for agent in spec.get("agents", []):
        bound = [tools_by_id[t]["id"] for t in agent.get("tools", []) if t in tools_by_id]
        lines.append(f"# agent {agent['id']}: {agent.get('role', '')}")
        lines.append(f"def {agent['id']}_node(state: State) -> State:")
        lines.append(f"    # tools: {', '.join(bound) if bound else 'none'}")
        lines.append("    return state")
        lines.append("")
    lines.append("# HITL gate hook for HIGH_IRREVERSIBLE tools")
    lines.append("def hitl_gate(state: State) -> State:")
    lines.append("    return state")
    lines.append("")
    entry = spec.get("flow", {}).get("entry_point", "")
    lines.append(f"# routing: entry {entry}; edges:")
    for edge in spec.get("flow", {}).get("data_flow_edges", []):
        lines.append(f"#   {edge['from']} -> {edge['to']} when {edge.get('condition', 'always')}")
    return "\n".join(lines)


# ==============================================================================
# VERIFICATION HARNESS (DO NOT MODIFY)
# ==============================================================================
if __name__ == "__main__":
    spec_file = Path(__file__).parent / "open_agent_spec.yaml"
    spec_data = load_spec(spec_file)
    errors = validate_spec(spec_data)
    assert not errors, f"Open Agent Spec validation failed: {errors}"

    compiled = compile_to_framework(spec_data, target="LangGraph")
    assert isinstance(compiled, str) and len(compiled.strip()) > 40, "Compiled output too short"

    print("=== Compiled Open Agent Spec Skeleton (LangGraph) ===")
    print(compiled)
    print("\n[PASS] Part 1 — Open Agent Spec Portability Adapter verified.")
