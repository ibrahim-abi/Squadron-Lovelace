# Mission 12 Squadron Documentation (`mission-12-doc.md`)

**Course:** Conversational AI (WS 2026/27) — Week 12: Tool Connectivity Protocols — Model Context Protocol (MCP)  
**Sector Waypoint:** `SEC-12-M33` (Triangulum Galaxy — `Messier 33` / `NGC 604`, `2.73 Million ly` from Sol)  
**AURA Subsystem:** Subsystem 12 — Universal Tool Gateway & Sensor Interlink (`78.1%` -> `85.2%` Consciousness Integrity)  
**Squadron Name:** Lovelace (Squadron Turing, Alpha-1 in the portal)  
**Public GitHub Repository URL:** https://github.com/ibrahim-abi/Squadron-Lovelace (folder `mission-12/`)  
**Submission Date:** 2026-12-08

---

## 1. Squadron Roster & Station Sign-Off Table

| Station Role | Cadet Full Name | Deliverable File | Verification Status |
| :--- | :--- | :--- | :--- |
| **Systems Architect** | Muhammad Ibrahim | `mcp_stateless_server.py` | `PASS` (harness exit 0) |
| **Communications & Protocol Officer** | Anas Asif Hussain Shaik | `jsonrpc_frame_sanitizer.py` | `PASS` (harness exit 0) |
| **Data & Payload Specialist** | Areej Ilyas | `progressive_disclosure_router.py` | `PASS` (harness exit 0) |
| **Security & Ethics Sentinel** | Arun Dev Valavath | `mcp_armor_sentinel.py` | `PASS` (harness exit 0) |

> Names are taken from the squadron station table in the project notes. Please confirm them against the official Lovelace roster before submission.

---

## 2. Integrated Stateless MCP Gateway & Security Architecture

### 2.1 ASCII System Architecture (Universal PDF Export Compatible)

```text
          +------------------------------------------------------------+
          |   AURA Host & 1:1 MCP Client (SEC-12-M33 Triangulum Bus)   |
          +-----------------------------+------------------------------+
                                        |
                                        v
          +------------------------------------------------------------+
          | Part 3: ProgressiveDisclosureRouter (Deferred Hydration)   |
          |   50-Tool Catalog -> Top-k Schemas (Slashes Context Tax)   |
          +-----------------------------+------------------------------+
                                        |
                                        v
          +------------------------------------------------------------+
          | Part 2: JSONRPCFrameSanitizer (stdio / Streamable HTTP)    |
          |   Strips stdout Banners + Enforces JSON-RPC 2.0 & _meta    |
          +--------------+------------------------------+--------------+
                         |                              |
                  Valid Frame                    Malformed Frame
                         |                              |
                         v                              v
          +------------------------------+   +-------------------------+
          | Part 4: MCPArmorSentinel     |   | -32700 Parse Error /    |
          | SHA-256 Schema Pinning + IAM |   | -32600 Invalid Request  |
          | + Model Armor Injection Scan |   +-------------------------+
          +--------------+---------------+
                         |
               Verified & Authorized
                         |
                         v
          +------------------------------------------------------------+
          | Part 1: MCPStatelessServer (2026-07-28 Stateless Core)     |
          |   tools/* | resources/* | prompts/* (Zero Sticky Sessions) |
          +------------------------------------------------------------+
```

### 2.2 Mermaid Flowchart

```mermaid
graph TD
    Host["AURA Host & MCP Client"] --> Router["Part 3: Progressive Disclosure Router"]
    Router --> Sanitizer["Part 2: JSON-RPC 2.0 & stdio Sanitizer"]
    Sanitizer -->|"Malformed / Polluted"| Err["-32700 / -32600 Error"]
    Sanitizer -->|"Valid 2026-07-28 Frame"| Armor["Part 4: MCP Armor Sentinel (SHA-256 Pinning + IAM)"]
    Armor -->|"Rug-Pull / Poisoned"| Quar["QUARANTINED + Audit Log"]
    Armor -->|"Verified & Authorized"| Server["Part 1: Stateless MCP Server (Pod A / Pod B)"]
    Server --> Out["Verified NGC 604 Telemetry (AURA -> 85.2%)"]
```

**Architectural Summary:**
The 2026-07-28 Stateless Core removes sticky `initialize` / `initialized` sessions. Every request carries its own `_meta.protocolVersion`, so any replica (Pod A or Pod B) can answer it with no prior handshake, and this is what allows horizontal failover. The Progressive Disclosure Router keeps only a small index in context and hydrates the full schema for the top-k tools, which cuts the eager schema cost from 9,000 to 660 tokens for the 50-tool registry. Frames pass through the JSON-RPC sanitizer, which strips stdio banners and enforces strict 2.0 framing. Finally the Armor Sentinel checks IAM, the SHA-256 schema pin and Model Armor signatures before a tool call is allowed, which closes the rug-pull and tool-poisoning gaps.

---

## 3. Station-by-Station Experimental Reports

### Section A — Systems Architect (`mcp_stateless_server.py`)
- **Stateless `_meta` Negotiation & Replica Failover Trace:**
  - Protocol Version Verified: `2026-07-28`
  - Replica A -> Replica B Failover Result: `PASS` (a `tools/call` sent to `pod-b` with no prior handshake returns `"replica": "pod-b"`)
  - Methods Verified: `tools/list`, `tools/call`, `resources/read`, `prompts/get`
  - Outdated version `2024-11-05` returns `-32600`; unknown method returns `-32601`

### Section B — Communications & Protocol Officer (`jsonrpc_frame_sanitizer.py`)
- **Fault Injection & Error Code Matrix:**

| Test Case | Input Anomaly | Expected Code | Observed Verdict |
| :--- | :--- | :---: | :--- |
| `T1` | Prepended `INFO:` / `DEBUG:` stdout banner pollution | Valid Frame | `[PASS]` |
| `T2` | Corrupt / truncated JSON syntax | `-32700` | `[PASS]` |
| `T3` | Plain non-JSON stdout line (no `{`) | `-32700` | `[PASS]` |
| `T4` | Missing `jsonrpc: "2.0"` field | `-32600` | `[PASS]` |
| `T5` | `result` and `error` both present | `-32600` | `[PASS]` |

### Section C — Data & Payload Specialist (`progressive_disclosure_router.py`)
- **Context Economics Benchmark (50-Tool Starship Registry):**
  - Eager Upfront Loading Tax ($T_{\text{eager}}$): `9,000 tokens` (50 x 180)
  - Progressive Disclosure Tax ($T_{\text{prog}}$): `660 tokens` (120 index + 3 x 180)
  - **Net Token Savings (%):** `92.67%` | **Compression Multiplier:** `13.64x`
  - Top-3 hydrated tools for the query `spectroscopy calibration NGC 604` are all spectroscopy tools (verified by the harness).

### Section D — Security & Ethics Sentinel (`mcp_armor_sentinel.py`)
- **Ship Anomaly 12 Defense Verification:**
  - Benign Tool Call + Valid IAM Role + Matching SHA-256 Digest: `ALLOWED`
  - Post-Approval Rug-Pull Schema Mutation: `QUARANTINED_RUG_PULL` (SHA-256 mismatch)
  - Tool Poisoning (`<IMPORTANT> ... exfiltrate ...`) in the live schema: `QUARANTINED_RUG_PULL`
  - Indirect injection in arguments (`ignore previous instructions ...`): `BLOCKED_MODEL_ARMOR`
  - Unauthorized caller scope (`guest-drone@untrusted.iam`): `DENIED_IAM`
  - The audit log holds one structured UTC entry per call (4 in the harness).

---

## 4. End-to-End Verification Terminal Output

```text
$ python mcp_stateless_server.py
[PASS] Architect: Stateless 2026-07-28 MCP Server & Replica Failover Confirmed.

$ python jsonrpc_frame_sanitizer.py
[PASS] Protocol: JSON-RPC 2.0 Frame Validator & stdio Banner Sanitizer Confirmed.

$ python progressive_disclosure_router.py
[PASS] Data: Progressive Disclosure Confirmed (Eager=9000 tok -> Progressive=660 tok | Saved 92.67% / 13.64x).

$ python mcp_armor_sentinel.py
[PASS] Security: MCP Armor Sentinel Confirmed (4 audit log entries recorded).
```

---

## 5. Squadron Dialectic Seminar Reflection

> Draft for the squadron to review and edit in its own words before submission.

1. **Stateless Core (`2026-07-28`) vs. Legacy Stateful Sessions:** Removing sticky `initialize` / `initialized` sessions means no replica holds per-client state. A request can land on any pod, which makes autoscaling and failover simple. The cost is that every request has to carry its protocol version and context, which is why the `_meta` check is per request.
2. **Progressive Disclosure & Code-Execution Filtering:** Progressive disclosure adds one discovery round-trip, because the model must first search and then hydrate the schema. In exchange it removes the Tool Schema Context Tax: 9,000 tokens become 660 for a 50-tool registry, a 13.64x reduction. For registries of this size the trade is clearly worth it.
3. **Enterprise Governance (Google Cloud Remote MCP & Model Armor):** Static API keys and free-text tool docstrings are weak in production, since a tool description can change after approval (rug pull) or hide instructions (tool poisoning). IAM limits who may call a tool, SHA-256 schema pinning detects a changed schema, and Model Armor-style signature scanning catches injected instructions. Together these close the gap that a single check would leave open.
