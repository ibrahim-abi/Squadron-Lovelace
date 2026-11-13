"""
Mission 08: Part 1 - Systems Architect
Module: rewoo_planner.py
Cadet: Muhammad Ibrahim (Systems Architect & Lead Engineer)
Squadron: Lovelace
Sector: SEC-08-CYG (Cygnus X-1 & Veil Nebula)

Description:
    Decoupled ReWOO (Reasoning WithOut Observation) DAG Engine:
    Topological execution levels, symbolic variable substitution (#E1..#EK),
    and Token-Cost Profiler comparing O(K^2) ReAct vs O(K) ReWOO.
"""

from __future__ import annotations
import re
from dataclasses import dataclass
from typing import List, Dict, Any, Tuple, Optional, Callable


@dataclass
class PlanStep:
    """Represents a single step in a ReWOO plan blueprint."""
    var_name: str          # e.g., "#E1"
    plan_desc: str         # e.g., "Scan radiation flux in corona"
    tool_name: str         # e.g., "Radiometer"
    raw_arg: str           # e.g., "wavelength=0.1nm"


class ReWOOPlanner:
    """Decoupled ReWOO Planner, DAG Builder and Executor."""

    def __init__(self, tool_registry: Optional[Dict[str, Callable[[str], str]]] = None) -> None:
        self.tool_registry: Dict[str, Callable[[str], str]] = tool_registry or {}

    def register_tool(self, name: str, func: Callable[[str], str]) -> None:
        self.tool_registry[name] = func

    def parse_blueprint(self, blueprint_text: str) -> List[PlanStep]:
        """
        Parses a ReWOO blueprint containing:
            Plan: <reasoning>
            #E1 = ToolName[raw_arg]
        into structured PlanStep objects.
        """
        steps: List[PlanStep] = []
        lines = [line.strip() for line in blueprint_text.strip().splitlines() if line.strip()]

        current_plan = ""
        # Regex matching: #E\d+ = ToolName[arg]
        step_pattern = re.compile(r"^(#E\d+)\s*=\s*(\w+)\[(.*)\]$")

        for line in lines:
            if line.startswith("Plan:"):
                current_plan = line[len("Plan:"):].strip()
            else:
                match = step_pattern.match(line)
                if match:
                    var_name, tool_name, raw_arg = match.groups()
                    step = PlanStep(
                        var_name=var_name,
                        plan_desc=current_plan or f"Execute {tool_name}",
                        tool_name=tool_name,
                        raw_arg=raw_arg.strip(),
                    )
                    steps.append(step)
                    current_plan = ""  # reset for next plan step
        return steps

    def build_dependency_levels(self, steps: List[PlanStep]) -> List[List[PlanStep]]:
        """
        Constructs a DAG based on variable dependencies (#E1, #E2...)
        and groups steps into parallel execution levels.
        """
        levels: List[List[PlanStep]] = []
        resolved_vars: set = set()
        remaining_steps = list(steps)

        while remaining_steps:
            current_level: List[PlanStep] = []
            unresolved: List[PlanStep] = []

            for step in remaining_steps:
                # Find all #E references in the raw_arg
                dependencies = set(re.findall(r"#E\d+", step.raw_arg))
                # If all dependencies are already resolved in prior levels, add to current level
                if dependencies.issubset(resolved_vars):
                    current_level.append(step)
                else:
                    unresolved.append(step)

            if not current_level:
                raise ValueError("Cyclic dependency or unresolvable variable reference in ReWOO blueprint.")

            levels.append(current_level)
            for s in current_level:
                resolved_vars.add(s.var_name)
            remaining_steps = unresolved

        return levels

    def execute_dag(
        self,
        steps: List[PlanStep],
    ) -> Dict[str, str]:
        """
        Executes the ReWOO DAG level by level, substituting resolved #E values
        into downstream tool arguments.
        Returns dictionary of resolved variable assignments { '#E1': 'result', ... }.
        """
        levels = self.build_dependency_levels(steps)
        environment: Dict[str, str] = {}

        for level_idx, level in enumerate(levels):
            for step in level:
                resolved_arg = step.raw_arg
                # Substitute all resolved variables #E_k with their environment values
                for var_name, val in environment.items():
                    resolved_arg = resolved_arg.replace(var_name, str(val))

                tool = self.tool_registry.get(step.tool_name)
                if tool is None:
                    environment[step.var_name] = f"ERR_TOOL_NOT_FOUND: {step.tool_name}"
                else:
                    try:
                        res = tool(resolved_arg)
                        environment[step.var_name] = str(res)
                    except Exception as exc:
                        environment[step.var_name] = f"ERR_EXECUTION_FAILURE: {str(exc)}"

        return environment

    @staticmethod
    def compare_token_cost(
        k_steps: int,
        base_tokens: int = 400,
        step_tokens: int = 150,
        obs_tokens: int = 100,
    ) -> Dict[str, Any]:
        """
        Compares cumulative token complexity for K-step ReAct vs. ReWOO.
        ReAct (Interleaved O(K^2)):
            C_ReAct(K) = sum_{t=1}^K [ L0 + (t-1)*L_step ] = K*L0 + [K*(K-1)/2]*L_step
        ReWOO (Decoupled O(K)):
            C_ReWOO(K) = 2*L0 + K*(L_step + L_obs)
        """
        # ReAct cumulative input tokens over K iterations
        react_tokens = 0
        current_context = base_tokens
        avg_step_expansion = step_tokens + obs_tokens
        for t in range(k_steps):
            react_tokens += current_context
            current_context += avg_step_expansion

        # ReWOO: Planner call (L0) + Solver call (L0 + K*(L_step + L_obs))
        # Total = 2*L0 + K*(L_step + L_obs)
        rewoo_tokens = (2 * base_tokens) + (k_steps * (step_tokens + obs_tokens))

        savings_tokens = react_tokens - rewoo_tokens
        savings_pct = (savings_tokens / react_tokens) * 100.0 if react_tokens > 0 else 0.0
        speedup_ratio = react_tokens / rewoo_tokens if rewoo_tokens > 0 else 1.0

        return {
            "k_steps": k_steps,
            "react_tokens": react_tokens,
            "rewoo_tokens": rewoo_tokens,
            "savings_tokens": savings_tokens,
            "savings_pct": savings_pct,
            "speedup_ratio": speedup_ratio,
        }


if __name__ == "__main__":
    print("[Systems Architect] Standalone ReWOO Planner Test:")
    planner = ReWOOPlanner()
    planner.register_tool("SensorArray", lambda arg: f"Flux_{arg}_Recorded")
    planner.register_tool("WarpSynthesizer", lambda arg: f"Vector_{arg}_Calculated")
    planner.register_tool("ShieldModulator", lambda arg: f"Shields_Aligned_With_{arg}")

    sample_blueprint = """
    Plan: Probe Cygnus X-1 X-ray flare spectrum.
    #E1 = SensorArray[sector=VeilNebula]
    Plan: Synthesize escape vector from sensor readings.
    #E2 = WarpSynthesizer[origin=#E1]
    Plan: Synchronously modulate shields according to probe data.
    #E3 = ShieldModulator[target=#E1]
    Plan: Combine vector and shields into final jump trajectory.
    #E4 = WarpSynthesizer[nav=#E2;def=#E3]
    """

    steps = planner.parse_blueprint(sample_blueprint)
    print(f"Parsed {len(steps)} plan steps.")
    levels = planner.build_dependency_levels(steps)
    print(f"Constructed {len(levels)} topological DAG execution levels:")
    for i, lvl in enumerate(levels):
        print(f"  Level {i}: {[s.var_name for s in lvl]}")

    results = planner.execute_dag(steps)
    print("Execution Environment Output:")
    for k, v in results.items():
        print(f"  {k} -> {v}")

    cost_comparison = ReWOOPlanner.compare_token_cost(k_steps=6)
    print(f"\nToken Cost Analysis (K=6):")
    print(f"  ReAct Total Tokens: {cost_comparison['react_tokens']}")
    print(f"  ReWOO Total Tokens: {cost_comparison['rewoo_tokens']}")
    print(f"  Savings: {cost_comparison['savings_pct']:.2f}% (Ratio: {cost_comparison['speedup_ratio']:.2f}x)")
