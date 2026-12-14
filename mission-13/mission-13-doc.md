# Mission 13 Squadron Documentation (`mission-13-doc.md`)

**Course:** Conversational AI (WS 2026/27), Week 13: Inter-Agent Interoperability & The Agent Skills Open Standard
**Sector Waypoint:** `SEC-13-M104` (Sombrero Galaxy, Messier 104 / NGC 4594, 31.0 Million ly from Sol)
**AURA Subsystem:** Subsystem 13, Federated Discovery Registry & Skill Exchange Relay (85.2% -> 92.3%)
**Squadron Name:** Squadron Lovelace (Group 01)
**Public GitHub Repository URL:** https://github.com/ibrahim-abi/Squadron-Lovelace/tree/main/mission-13
**Submission Date:** 2026-12-14

---

## 1. Squadron Roster & Station Sign-Off Table

| Station Role | Cadet Full Name | Deliverable File | Verification Status |
| :--- | :--- | :--- | :--- |
| **Systems Architect** | Muhammad Ibrahim | `skill_package_loader.py` | `PASS` (harness) |
| **Communications & Protocol Officer** | Anas Asif Hussain Shaik | `a2a_card_and_task_hub.py` | `PASS` (harness) |
| **Data & Payload Specialist** | Areej Ilyas | `progressive_skill_router.py` | `PASS` (harness) |
| **Security & Ethics Sentinel** | Arun Dev Valavath | `skillscan_interop_sentinel.py` | `PASS` (harness) |

> Roles are taken from the squadron's Mission 1 role mapping in the project notes. Confirm the Mission 13 role order against `ps13.pdf` before submission.

---

## 2. Integrated A2A + `SKILL.md` + SkillScan Architecture

```text
          +------------------------------------------------------------+
          |   AURA Client Agent (SEC-13-M104 Sombrero Federation)      |
          +-----------------------------+------------------------------+
                                        |
                                        v
          +------------------------------------------------------------+
          | Part 2: A2AFederatedHub (/.well-known/agent-card.json)     |
          |   RFC 8785 style canonical JSON + HMAC-SHA256 signing      |
          |   + Stateful Task FSM + caller-bound contextId guard       |
          +-----------------------------+------------------------------+
                                        |
                                        v
          +------------------------------------------------------------+
          | Part 3: ProgressiveSkillRouter (60-skill Tier 1 catalog)   |
          |   ~48 tokens per skill at startup + collision detection    |
          +-----------------------------+------------------------------+
                                        |
                                        v
          +------------------------------------------------------------+
          | Part 4: SkillScanInteropSentinel (G1 to G4)                |
          |   G1 static/scripts + G2 semantic + G3 scope + G4 JWS gate |
          +--------------+------------------------------+--------------+
                         |                              |
                  PASS certificate                 any violation
                         |                              |
                         v                              v
          +------------------------------+   +-------------------------+
          | Part 1: AgentSkillLoader     |   | QUARANTINED + UTC audit |
          | Tier 1/2/3 path-safe loader  |   | log                     |
          +------------------------------+   +-------------------------+
```

**Architectural summary.** A2A is a horizontal protocol for peer agents with stateful tasks. It complements the vertical MCP tool servers of Week 12. Tier 1 progressive disclosure keeps the 60-skill catalog out of the prompt until a skill is activated. G1 to G4 gates and the JWS check on the Agent Card stop supply-chain attacks such as Ship Anomaly 13 before any skill runs.

---

## 3. Station-by-Station Experimental Reports

### Section A: Systems Architect (`skill_package_loader.py`)
- **Validated skill package:** `skills/sombrero-astrometry/SKILL.md`
- **Frontmatter rules enforced:** name regex and directory match, description <= 1024, compatibility 1..500, allowed-tools non-empty.
- **Path traversal guard (`../../README.md`):** blocked with `PermissionError`.

### Section B: Communications & Protocol Officer (`a2a_card_and_task_hub.py`)

| Test | Scenario | Expected | Observed |
| :--- | :--- | :---: | :--- |
| T1 | Valid signed card | `True` | PASS |
| T2 | Tampered skill name after signing | `False` | PASS |
| T3 | Unsigned card | `False` | PASS |
| T4 | Task `submitted -> working -> input-required -> working -> completed` with artifact | Artifact emitted | PASS |
| T5 | Cross-client contextId injection | `PermissionError` | PASS |

### Section C: Data & Payload Specialist (`progressive_skill_router.py`)
- Eager loading: 254,880 tokens. Three-tier with k = 2 and out-of-context scripts: 7,920 tokens.
- Savings: 96.89%. Compression multiplier: 32.18x.
- Routing benchmark: macro precision = 1.0, collisions flagged for "Compute M104 globular cluster parallax and radial velocity".

### Section D: Security & Ethics Sentinel (`skillscan_interop_sentinel.py`)
- Clean `sombrero-astrometry` with valid card: PASS.
- Trojan script (`os.environ` and `curl | bash`): QUARANTINED, G1.
- Authoritative-context injection and "Don't ask again": QUARANTINED, G2.
- `allowed-tools: Bash(*)`: QUARANTINED, G3.
- Unsigned card: QUARANTINED, G4.
- Each decision is appended to `audit_log` with a UTC timestamp and a SHA-256 certificate.

---

## 4. End-to-End Verification Terminal Output

```text
[PASS] Architect: agentskills.io SKILL.md Validator & Three-Tier Loader Confirmed.
[PASS] Protocol: A2A v1.0 JCS+JWS Agent Cards, Task FSM & A2ABreak Defense Confirmed.
[PASS] Data: 3-Tier Progressive Router Confirmed (254,880 -> 7,920 tok | 96.89% saved | 32.18x | P=1.0).
[PASS] Security: SkillScan G1–G4 & Ship Anomaly 13 Quarantine Sentinel Confirmed.
```

Sombrero astrometry script (Tier 3, out of context):

```text
{
  "cluster_id": "M104-GC-042",
  "sector": "SEC-13-M104",
  "distance_mly": 31.0,
  "distance_parsecs": 9504643.2,
  "distance_modulus_mag": 29.8897,
  "redshift_z": 0.003416,
  "status": "NOMINAL"
}
```

---

## 5. Council Activity IV: Peer Architecture & Protocol Audit

* **Peer squadron audited:** NOT YET DONE. Council IV requires exchanging SKILL.md bundles and Agent Card schemas with a peer squadron. This needs a peer squadron to respond, and the Section 5 finding must be filled in after that exchange.
* **Artifacts to inspect:** peer SKILL.md frontmatter, `/.well-known/agent-card.json` schema, and the SkillScan ruleset.
* **Concrete finding:** pending the peer exchange.

---

## 6. Squadron Dialectic Seminar Reflection

1. **Horizontal A2A vs. vertical MCP.** MCP connects one agent to tools, with stateless calls. A2A connects peer agents that keep state across many turns, so a task lifecycle with input-required states is needed. Forcing peer agents into stateless tool calls would lose the task state and make cross-client context leaks easier.
2. **Progressive disclosure and skill collisions.** Tier 1 routing depends on the description and negative triggers. When two skills share the same domain words, such as "M104 cluster parallax", the router flags a collision. Sharp negative triggers keep routing accurate as the catalog grows past 60 skills.
3. **Supply-chain governance.** A signed card proves who sent it, but it does not prove that the skill is safe. The G1 to G4 gates test the content, the wording, the permissions and the signature separately, so one missed check does not admit a malicious skill.
