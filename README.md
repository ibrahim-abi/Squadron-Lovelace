# Squadron Lovelace (Group 01): Conversational AI (WS 2026/27)

Solution repository of **Squadron Lovelace** for the course *Conversational AI: History, Applications, and Future* (WS 2026/27).
Instructor reference repository: https://github.com/Unisvet/couse-c-ai

| Mission | Folder | Topic |
| :-: | :--- | :--- |
| 01 | [`mission-01/`](mission-01/) | The Architecture of Argument & Dialogic Protocols (Socratic Elenchus & Galilean 3-Persona Debate) |
| 02 | [`mission-02/`](mission-02/) | FST Dialogue Systems, Lovelace's Objection & Noisy Channels (FSTDialogueManager, Anti-Turing Protocol, Shannon Noisy Channel) |
| 03 | [`mission-03/`](mission-03/) | Multi-Head Attention, RoPE & Grouped-Query KV-Cache (PyTorch from scratch, VRAM/latency benchmark, FlashAttention & KV-cache DoS audit) |
| 04 | [`mission-04/`](mission-04/) | Direct Preference Optimization (DPO), Verbosity Regularization & Steering Vector Control (PyTorch DPO Loss, Bradley-Terry calibration, SimPO, Activation Steering & Alignment Tax Audit) |
| 05 | [`mission-05/`](mission-05/) | Dual-Path GraphRAG, Hybrid Search & the Google NotebookLM Grounding Lab (HNSW, BM25 + RRF, RAG provenance & safety) |
| 06 | [`mission-06/`](mission-06/) | The Autonomous Warp State Machine & Deliberation Loop (agent FSM, Bellman/MDP, ReAct loop guards) |
| 07 | [`mission-07/`](mission-07/) | Sagittarius A*: Gravitational Search Horizon & Process Reward Evaluator (MCTS/PUCT, Tree-of-Thoughts, PRMs) |
| 08 | [`mission-08/`](mission-08/) | Cygnus X-1: ReWOO-Reflexion Surgeon & MemGPT Virtual Pager (agent design patterns, sandboxed code repair, memory tiers) |
| 09 | [`mission-09/`](mission-09/) | The Tarantula Relay & TorchTPU Epistemic Router (Agentic / Corrective RAG, Self-RAG, MaxSim, route-hijack defense) |
| 10 | [`mission-10/`](mission-10/) | The Void Mirror, Semantic Entropy & the Dual-Defense Shield Wall (semantic entropy, injection defense, observability) |
| 11 | [`mission-11/`](mission-11/) | Andromeda Swarm Nexus: Multi-Agent Topologies, Handoff Contracts & Deadlock Defense (state graph, OCC blackboard, 3-colour DFS, Google ADK) |
| 12 | [`mission-12/`](mission-12/) | Triangulum Universal Tool Gateway: Model Context Protocol 2026-07-28 (stateless MCP server, JSON-RPC sanitizer, progressive disclosure, schema pinning) |
| 13 | [`mission-13/`](mission-13/) | Sombrero Federated Discovery & Skill Exchange: A2A v1.0 & SKILL.md (agentskills.io loader, JCS/JWS cards, skill router, SkillScan G1-G4) |
| 14 | [`mission-14/`](mission-14/) | Capstone Readiness, Conversational SRE & Ethical Safety Audit (Open Agent Spec, HITL Prime Directive gate, SRE circuit breaker, ethical audit card) |

Each mission folder is self-contained. See its `README.md` for the deliverables, how to run the engine and how to run the tests.

```bash
cd mission-01
pip install -r requirements.txt
python 04_dialogic_engine.py            # offline run, no API key needed
python -m pytest                        # test suite

cd ../mission-02
python 04_fst_noisy_simulator.py        # offline run, no API key needed
python -m pytest                        # test suite

cd ../mission-03                        # needs PyTorch: pip install -r requirements.txt
python 01_MultiHead_Attention_Core.py   # each of the three scripts runs on its own
python -m pytest                        # test suite

cd ../mission-04                        # needs PyTorch: pip install -r requirements.txt
python 01_DPO_Loss_Core.py              # each deliverable runs on its own
python -m pytest                        # test suite

cd ../mission-05 && python -m pytest    # missions 05-14: each folder has its own tests/ or harness
cd ../mission-11 && python -m pytest
cd ../mission-12 && python -m pytest
cd ../mission-13 && python -m pytest    # runs each module's [PASS] harness
cd ../mission-14 && python -m pytest    # runs each module's [PASS] harness
```

Bounties (Ship Anomalies) are in [`bounties/`](bounties/), one folder per bounty (`bounty-01/` to `bounty-11/`), each with its own runnable script.

**Station officers:** Ibrahim (Lead Architect), Anas Asif Hussain Shaik (Protocol & Systems Officer), Areej Ilyas (Data & Memory Engineer), Arun Dev Valavath (Security & Alignment Specialist).
