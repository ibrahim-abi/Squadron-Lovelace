"""
Ship Anomaly 01: Socratic Aporia Breach  (Squadron Lovelace, Group 01)

Reuses the Mission 1 Socratic elenchus engine (mission-01/04_dialogic_engine.py) to drive a
3-turn Socratic elenchus on a universal claim: Premise -> Counter-Example -> Aporia state.
The engine is rule-based: each turn is a deterministic rule that checks the claim for a
contradiction, and a turn that finds one moves the state machine to the aporia state.
The rule-based defaults are the sycophancy defence (no generic fallback).
The run is offline and deterministic (scripted simulator, no API key).

Run from this folder:
    python anomaly01_aporia_trace.py
Writes anomaly01_aporia_trace.md next to this file.
"""
import importlib.util
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ENGINE_PATH = HERE.parent.parent / "mission-01" / "04_dialogic_engine.py"
OUT_PATH = HERE / "anomaly01_aporia_trace.md"


def load_engine():
    spec = importlib.util.spec_from_file_location("dialogic_engine", ENGINE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["dialogic_engine"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    eng_mod = load_engine()
    tel = eng_mod.Telemetry(color=False, show_rpc=True)
    voice = eng_mod.Voice(eng_mod.MockSimulator(), tel)
    engine = eng_mod.run_socratic(tel, voice)

    terminal = engine.state.value
    depth = engine.k
    transitions = len(engine.history)
    reached_aporia = "APORIA" in terminal.upper()

    header = [
        "# Ship Anomaly 01: Socratic Aporia Breach — Trace",
        "",
        "Source engine: `mission-01/04_dialogic_engine.py` (Socratic elenchus FSM, offline simulator).",
        f"Terminal state: `{terminal}` at depth k={depth}, {transitions} transitions.",
        f"Aporia reached: {'YES' if reached_aporia else 'NO'}",
        "",
        "## Transcript",
        "",
        "```text",
    ]
    body = tel.lines
    footer = ["```", ""]

    OUT_PATH.write_text("\n".join(header + body + footer), encoding="utf-8")
    print(f"[Bounty 01] terminal={terminal} depth={depth} transitions={transitions} aporia={reached_aporia}")
    print(f"[Bounty 01] wrote {OUT_PATH}")
    return 0 if reached_aporia else 1


if __name__ == "__main__":
    sys.exit(main())
