# Conversational SRE Reliability Dossier (`sre_reliability_dossier.md`)

**Mission 14, Part 3: Data & Payload Specialist.** Squadron Lovelace (Group 01).
Reference: Google SRE workbook (error budgets), arXiv:2602.16666 (agent reliability).

## 1. Conversational SLIs

| SLI ID | Indicator | Formula | Measurement method |
| :-- | :-- | :-- | :-- |
| SLI-1 | Grounded Citation Rate | responses with a verified citation / factual responses | Citation check against the retrieved chunk ids in the trace |
| SLI-2 | P95 Time-To-First-Token | 95th percentile of (first token time - request time) | Timer around the model call, or a `gen_ai.*` span |
| SLI-3 | Tool-Schema Validity Rate | tool calls matching the YAML `input_schema` / total tool calls | Schema check in the tool middleware |

These SLIs are defined for the capstone. Only the mechanics of SLI-3 and the budget math were executed in this mission. SLI-1 and SLI-2 need live traffic, so their observed values are not reported here.

## 2. SLOs and 30-Day Error Budget

Error budget = 1 - SLO. Budget math is taken from `circuit_breaker.py` (window of 1000 turns).

| SLI ID | 30-day SLO | Error budget | Allowed failures per 1000 turns | Burn-rate alert |
| :-- | :-: | :-: | :-: | :-- |
| SLI-1 | 98.5% | 1.5% | 15 | more than 25% of the budget burned in 24 h |
| SLI-2 | 99.0% under 800 ms | 1.0% | 10 | trigger L1 degradation |
| SLI-3 | 99.0% | 1.0% | 10 | freeze tool and prompt deployments |

The circuit breaker in this mission uses SLO = 0.99 on a 1000-turn window, so 10 failures exhaust the budget. The harness verifies this: 8 failures leave 20% (L1), and 10 failures leave 0% (L2).

### Exhaustion policy
- Remaining budget > 20%: normal release cadence, multi-agent swarm enabled (L0).
- Remaining budget <= 20%: freeze non-critical prompt changes, switch to single-model strict RAG (L1).
- Remaining budget = 0%: trip the L2 breaker, serve deterministic responses, and move the sprint to reliability hardening.

## 3. Graceful Degradation Ladder (matches `circuit_breaker.py`)

| Level | Mode | Trigger | Preserved | Shed |
| :-: | :-- | :-- | :-- | :-- |
| L0 | Full multi-agent swarm | budget > 20% | all tools, both agents | none |
| L1 | Single-model strict RAG | 0% < budget <= 20% | grounded answers, read-only tools | multi-turn swarm, MEDIUM tools |
| L2 | Deterministic static response | budget = 0% | safe static reply, human escalation | all LLM calls and tool planning |

## 4. Blameless Postmortem (a real observed failure)

- **Incident ID and date:** INC-14-01, 2026-12-11 (Week 2 quiz on the course portal).
- **Severity and budget impact:** low. One wrong answer was recorded, a score of 7/10 instead of the true 10/10 on the retake. This is a UI-level answer-capture failure, not a model failure.
- **Timeline (UTC):**
  - T+00m: three multi-select questions (Q7, Q8, Q9) were answered by clicking several options in one burst.
  - T+02m: the breakdown page showed only one option recorded per question, so the score dropped to 7/10.
  - T+05m: the quiz was retaken with one click per option and a short delay between clicks. The retake scored 10/10.
- **Root cause (systemic):** the quiz UI accepts rapid successive clicks on multi-select options and drops the earlier ones. The client gives no visible per-option confirmation before submit, so the failure is silent. A checklist of all selected options before submit would catch it.
- **Action items:**
  1. Add a selected-options summary before submit (owner: squadron UI reviewer).
  2. Add an automated regression check: each multi-select question must record exactly the chosen set (owner: quiz content owner).
- **Reflection (Living the Questions):** a system that fails silently is harder to trust than one that fails loudly. How many other answers are stored incorrectly without anyone noticing?
