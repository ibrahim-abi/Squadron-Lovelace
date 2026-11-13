"""
Mission 08: Part 2 - Communications & Protocol Officer
Module: reflexion_surgeon.py
Cadet: Anas Asif Hussain Shaik (Communications & Protocol Officer)
Squadron: Lovelace
Sector: SEC-08-CYG (Cygnus X-1 & Veil Nebula)

Description:
    3-Actor Reflexion Loop (Actor -> Evaluator -> Self-Reflection) with AST traceback surgery,
    bounded sliding episodic memory (Omega = 3), and SHA-256 patch deduplication.
"""

from __future__ import annotations
import re
import hashlib
from typing import List, Dict, Any, Optional, Tuple, Callable


class ReflexionSurgeon:
    """Orchestrates deterministic AST Traceback parsing, verbal reflection, and repair."""

    def __init__(self, memory_window: int = 3) -> None:
        self.memory_window = memory_window  # Omega = 3
        self.episodic_memory: List[str] = []
        self.patch_hashes: List[str] = []

    @staticmethod
    def parse_traceback(stderr_text: str) -> Dict[str, Any]:
        """
        Parses Python error stack trace to extract:
            - file
            - line_number
            - exception_type
            - fault_summary
        """
        diag = {
            "file": "unknown",
            "line_number": -1,
            "exception_type": "UnknownException",
            "fault_summary": "Unspecified runtime fault",
        }

        # Match: File "...", line X, in ...
        file_line_matches = re.findall(r'File\s+"([^"]+)",\s+line\s+(\d+)', stderr_text)
        if file_line_matches:
            last_file, last_line = file_line_matches[-1]
            diag["file"] = last_file
            diag["line_number"] = int(last_line)

        # Match exception line, e.g., "ZeroDivisionError: division by zero" or "KeyError: 'foo'"
        exc_match = re.search(r"([A-Za-z_][A-Za-z0-9_]*Error|[A-Za-z_][A-Za-z0-9_]*Exception):\s*(.*)", stderr_text)
        if exc_match:
            diag["exception_type"] = exc_match.group(1).strip()
            diag["fault_summary"] = exc_match.group(2).strip()
        else:
            # Fallback to last non-empty line
            lines = [line.strip() for line in stderr_text.strip().splitlines() if line.strip()]
            if lines:
                diag["fault_summary"] = lines[-1]

        return diag

    def generate_verbal_reflection(self, diag: Dict[str, Any], failed_code: str) -> str:
        """
        Synthesizes a structured natural-language self-reflection r_k diagnosing the fault
        and prescribing a concrete corrective constraint for the next trial.
        Maintains bounded episodic memory: M_ep^(k+1) = Tail_Omega(M_ep^(k) union {r_k}).
        """
        exc = diag["exception_type"]
        line_num = diag["line_number"]
        summary = diag["fault_summary"]

        reflection = (
            f"Reflection [Trial {len(self.episodic_memory) + 1}]: "
            f"Execution failed with {exc} at line {line_num} ('{summary}'). "
            f"Corrective Directive: Ensure proper input bounds and defensive guardrails against {exc}."
        )

        self.episodic_memory.append(reflection)
        # Enforce sliding memory window Omega = 3
        if len(self.episodic_memory) > self.memory_window:
            self.episodic_memory = self.episodic_memory[-self.memory_window:]

        return reflection

    def is_duplicate_patch(self, candidate_code: str) -> bool:
        """
        Normalizes whitespace and computes SHA-256 hash to intercept cyclic repetitive patches.
        """
        normalized = "".join(candidate_code.split())
        code_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        if code_hash in self.patch_hashes:
            return True
        self.patch_hashes.append(code_hash)
        return False

    def run_repair_loop(
        self,
        initial_code: str,
        test_fn: Callable[[str], Tuple[bool, str]],
        patch_generator: Callable[[str, List[str]], str],
        max_trials: int = 4,
    ) -> Dict[str, Any]:
        """
        Executes the 3-Actor Reflexion loop (Actor -> Evaluator -> Self-Reflection).
        """
        current_code = initial_code
        self.patch_hashes.clear()
        self.episodic_memory.clear()

        for trial in range(1, max_trials + 1):
            if self.is_duplicate_patch(current_code) and trial > 1:
                return {
                    "success": False,
                    "final_code": current_code,
                    "trials_completed": trial,
                    "error": "Cyclic patch detected: SHA-256 match in patch history.",
                    "reflections": list(self.episodic_memory),
                }

            # Evaluator M_e evaluates the code against unit tests
            passed, stderr = test_fn(current_code)
            if passed:
                return {
                    "success": True,
                    "final_code": current_code,
                    "trials_completed": trial,
                    "error": None,
                    "reflections": list(self.episodic_memory),
                }

            # Self-Reflection M_sr diagnoses failure
            diag = self.parse_traceback(stderr)
            reflection = self.generate_verbal_reflection(diag, current_code)

            # Actor M_a synthesizes next candidate patch
            current_code = patch_generator(current_code, list(self.episodic_memory))

        return {
            "success": False,
            "final_code": current_code,
            "trials_completed": max_trials,
            "error": "Max trials exceeded without passing unit tests.",
            "reflections": list(self.episodic_memory),
        }


if __name__ == "__main__":
    print("[Communications Officer] Standalone Reflexion Surgeon Test:")
    surgeon = ReflexionSurgeon(memory_window=3)

    sample_stderr = """
    Traceback (most recent call last):
      File "warp_calibration.py", line 42, in calculate_flux_ratio
        return baseline_flux / observed_attenuation
    ZeroDivisionError: division by zero
    """
    diag = surgeon.parse_traceback(sample_stderr)
    print("Parsed Traceback Diagnostic:")
    for k, v in diag.items():
        print(f"  {k}: {v}")

    refl = surgeon.generate_verbal_reflection(diag, "def calculate_flux_ratio(b, o): return b / o")
    print(f"\nGenerated Verbal Reflection:\n  {refl}")
    print(f"Episodic Memory Size: {len(surgeon.episodic_memory)}")
