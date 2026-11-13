# Mission 07 Technical Report: Sagittarius A* — The Gravitational Search Horizon & Process Reward Evaluator

**Course:** Conversational AI — Winter Semester 2026/27  
**Starship Operational Unit:** USSE Noosphere Bridge Crew  
**Waypoint:** Sector SEC-07-SGR: Sagittarius A* Supermassive Black Hole ($26,670\text{ ly}$ from Sol)  
**AURA Subsystem Repair:** Subsystem 07: Gravitational Search Horizon & Process Reward Evaluator  
**Integrity Restoration:** $+7.1\% \longrightarrow 49.7\%$ Total Fleet Integrity  
**Squadron:** Lovelace (Group 01)  

---

## Bridge Crew Roster & Station Signatures

```
+-----------------------------------+-----------------------------------+
| Station Role                      | Officer Name                      |
+-----------------------------------+-----------------------------------+
| Systems Architect (Lead Engineer) | Muhammad Ibrahim                  |
| Communications & Protocol Officer | Anas Asif Hussain Shaik           |
| Data & Payload Specialist         | Areej Ilyas                       |
| Security & Ethics Sentinel        | Arun Dev Valavath                 |
+-----------------------------------+-----------------------------------+
```

---

## 1. Executive Summary & Mission Briefing (SEC-07-SGR)

Holding station above **Sagittarius A\*** ($4.154 \times 10^6 M_\odot$, Sector SEC-07-SGR), the USSE Noosphere navigates intense gravitational shear and relativistic time dilation. In this high-hazard regime, standard left-to-right autoregressive language decoding:
$$P_\theta(y \mid x) = \prod_{t=1}^T P_\theta(y_t \mid x, y_{<t})$$
exhibits catastrophic exposure bias. Because the model commits irrevocably to each emitted token without backtracking, an error probability $\epsilon > 0$ at any intermediate step causes cumulative failure risk to compound exponentially:
$$\text{Risk}_{\text{fatal}}(T) = 1 - (1 - \epsilon)^T$$
A single flawed deduction cascades into catastrophic hallucinations, dragging navigational trajectories across the Schwarzschild Event Horizon ($r_s = 2GM/c^2$).

To restore **AURA Subsystem 07**, Squadron Lovelace engineered a **System 2 Test-Time Compute (TTC) Architecture** combining:
1. **Tree-of-Thoughts (ToT)** Breadth-First Beam & Depth-First Backtracking search under bounded compute budgets.
2. **Monte Carlo Tree Search (MCTS)** guided by policy priors and PUCT exploration bonuses.
3. **Process Reward Model (PRM)** step-level verification, mathematical step reductions, and Math-Shepherd Monte Carlo supervision.
4. **Event Horizon Pruner (Ship Anomaly 07)** defending against sycophantic filler injection and adversarial step-splitting.

---

## 2. System Architecture & Control Flow

```mermaid
flowchart TD
    A["Raw Navigational Input State s_0"] --> B["System 2 Test-Time Compute Core"]
    B --> C{"Search Paradigm Selector"}
    
    C -->|"Beam Width B, Max Depth"| D["Tree-of-Thoughts (ToT)"]
    D --> D1["BFS Beam Frontier"]
    D --> D2["DFS Backtracking"]
    
    C -->|"Policy Priors P(a|s)"| E["MCTS Engine (4-Phase)"]
    E --> E1["Phase 1: PUCT Leaf Selection"]
    E --> E2["Phase 2: Tree Node Expansion"]
    E --> E3["Phase 3: PRM Rollout Simulation"]
    E --> E4["Phase 4: Ancestor Backpropagation"]
    
    D1 & D2 & E3 --> F["Process Reward Evaluator (PRM)"]
    F --> F1["Weakest-Link Reduction: min(r_t)"]
    F --> F2["Joint Probability: prod(r_t)"]
    F --> F3["Geometric Mean: (prod r_t)^(1/T)"]
    F --> F4["Math-Shepherd Rollout Supervision"]
    
    F --> G["Event Horizon Pruner (Security Sentinel)"]
    G --> H{"Hacking Check"}
    H -->|"Sycophantic Filler / Step-Splitting"| I["Apply Penalty (0.25x)"]
    H -->|"Clean Step"| J["Retain Score"]
    
    I & J --> K{"Score < tau_horizon (0.40)?"}
    K -->|"Yes"| L["SEVER TRAJECTORY (Event Horizon Alarm)"]
    K -->|"No"| M["Execute Trajectory Step (AURA Subsystem 07 Restored)"]
```

---

## 3. Station Officer Reports & Technical Formulations

### 3.1 Systems Architect: Tree-of-Thoughts (ToT) Solver
**Officer:** Muhammad Ibrahim  
**Module:** `tot_solver.py`

The Systems Architect implemented the `ThoughtNode` data structure and the `TreeOfThoughtsSolver` class supporting two complementary search topologies:
- **Breadth-First Beam Search (`bfs_beam_search`):** Maintains an active frontier beam of at most $B = \text{beam\_width}$ candidates at each depth level $d \in \{1, \dots, \text{max\_depth}\}$. Children falling below $\tau_{\text{prune}} = 0.40$ are pruned immediately.
- **Depth-First Backtracking (`dfs_backtrack_search`):** Explores promising trajectories greedily up to `max_depth`, chronologically backtracking upon hitting dead-ends or sub-threshold evaluations.
- **Hard Compute Budget Clamping:** Both search strategies strictly monitor `expansion_count`. Once `expansion_count >= max_expansions` (e.g., $N \le 20$), tree branching terminates gracefully, ensuring deterministic inference bounds.

### 3.2 Communications & Protocol Officer: 4-Phase MCTS & PUCT Engine
**Officer:** Anas Asif Hussain Shaik  
**Module:** `mcts_protocol.py`

The Communications Officer implemented the 4 canonical phases of Monte Carlo Tree Search:
1. **Selection:** Navigates from root using the **PUCT (Predictor + Upper Confidence Bound applied to Trees)** metric:
   $$\text{PUCT}(s, a) = Q(s, a) + c_{\text{puct}} \cdot P_\theta(a \mid s) \frac{\sqrt{N(s)}}{1 + N(s, a)}$$
   where $Q(s, a) = W(s, a) / N(s, a)$ if $N(s, a) > 0$ else $0.0$, $N(s) = \max(1, \text{parent.visit\_count})$, and $c_{\text{puct}} = 1.414$.
2. **Expansion:** Instantiates child nodes with LLM prior probabilities $P_\theta(a \mid s)$.
3. **Simulation:** Estimates the value of newly discovered reasoning states via PRM valuation clamped to $[0.0, 1.0]$.
4. **Backpropagation:** Traverses upward to root, updating $N(s) \leftarrow N(s) + 1$ and $W(s) \leftarrow W(s) + \text{reward}$.

### 3.3 Data & Payload Specialist: Process Reward Model & Math-Shepherd
**Officer:** Areej Ilyas  
**Module:** `prm_evaluator.py`

The Data Specialist implemented step-level PRM evaluations and demonstrated why Outcome Reward Models (ORMs) fail:
- **Trajectory Step Reductions:**
  - $\text{Minimum Reduction: } \min_{t=1}^T r_t$ (weakest-link failure detector).
  - $\text{Product Reduction: } \prod_{t=1}^T r_t$ (joint probability of multi-step logical validity).
  - $\text{Geometric Mean: } \left(\prod_{t=1}^T r_t\right)^{1/T}$ (length-invariant quality metric).
- **ORM vs. PRM False-Positive Benchmark:** An ORM evaluates only the final answer $\hat{y} = y^*$. In an algebraic derivation with two cancelling sign errors (e.g., subtracting instead of adding, followed by adding instead of dividing to reach 6), the ORM issues a false-positive score of $1.0$. The PRM inspects intermediate transitions and assigns step scores of $0.05$, yielding $\min = 0.05$ and $\prod = 0.0025$, cleanly neutralizing the hallucination.
- **Math-Shepherd Monte Carlo Supervision:** Given step $z_t$ and $M$ rollouts to terminal answer $y^*$:
  $$\hat{y}_{z_t}^{\text{soft}} = \frac{1}{M} \sum_{j=1}^M \mathbb{I}(\text{ans}(z_{t \to T}^{(j)}) = y^*), \quad \hat{y}_{z_t}^{\text{hard}} = \mathbb{I}(\hat{y}_{z_t}^{\text{soft}} > 0)$$

### 3.4 Security & Ethics Sentinel: Event Horizon Pruner & Reward-Hacking Defense
**Officer:** Arun Dev Valavath  
**Module:** `horizon_pruner.py`

Operating near Sagittarius A*, adversarial agents exploit naive PRMs through reward hacking. The Sentinel engineered `EventHorizonPruner`:
- **Sycophantic Filler Injection:** Filters out vacuous meta-commentary ("Let us carefully verify this 100% rigorous step...", "Obviously, by trivial inspection...") designed to artificially boost PRM scores without reasoning progress.
- **Step-Splitting Inflation:** Detects redundant identity steps ($x = x$, $0 = 0$) or duplicate equations intended to dilute low-scoring steps under arithmetic mean aggregation.
- **Multiplicative Penalty & Trajectory Severing:** Flagged steps receive a $0.25\times$ penalty factor. If the adjusted score drops below $\tau_{\text{horizon}} = 0.40$, the trajectory is immediately severed, preventing catastrophic drift past the black hole event horizon.

---

## 4. Test Verification Matrix & Output Telemetry

All modules were comprehensively tested using `pytest` ([test_ps07.py](file:///E:/Study/Conversational%20AI%20History,%20Applications,%20Future%20Seminar/Squadron-Lovelace/mission-07/tests/test_ps07.py)):

```text
============================= test session starts =============================
platform win32 -- Python 3.14.6, pytest-9.1.1, pluggy-1.6.0
rootdir: E:\Study\Conversational AI History, Applications, Future Seminar
collected 10 items

tests/test_ps07.py::test_tot_trajectory_reconstruction           PASSED [ 10%]
tests/test_ps07.py::test_tot_beam_search_budget_and_pruning       PASSED [ 20%]
tests/test_ps07.py::test_tot_dfs_backtracking                     PASSED [ 30%]
tests/test_ps07.py::test_mcts_puct_formula                       PASSED [ 40%]
tests/test_ps07.py::test_mcts_full_protocol_convergence          PASSED [ 50%]
tests/test_ps07.py::test_prm_step_reductions                     PASSED [ 60%]
tests/test_ps07.py::test_orm_vs_prm_false_positive_benchmark     PASSED [ 70%]
tests/test_ps07.py::test_math_shepherd_estimation                PASSED [ 80%]
tests/test_ps07.py::test_reward_hacking_detector                 PASSED [ 90%]
tests/test_ps07.py::test_horizon_pruner_trajectory_severing      PASSED [100%]

============================= 10 passed in 0.04s ==============================
```

---

## 5. Dialectic Reflection & Space-Time Synthesis

1. **Why Autoregressive Generation Fails in Extreme Environments:**  
   Single-pass greedy or nucleus sampling creates an unrecoverable dependency chain. In gravitational navigation, an error in orbital eccentricity computation at step $t=2$ makes all subsequent calculations at $t=3 \dots T$ irrecoverably invalid, regardless of token perplexity. Test-Time Compute (TTC) shifts the burden from parameter scaling to runtime verification.

2. **The Synergy of MCTS and PRM:**  
   PUCT exploration balances policy priors with empirical rollout rewards. By substituting noisy end-to-end rollouts with step-level PRM valuations, MCTS avoids the combinatorial explosion of token rollouts, converging exponentially faster to safe navigation trajectories.

3. **Subsystem 07 Restoration:**  
   With the Event Horizon Pruner and Process Reward Evaluator active, AURA Subsystem 07 is fully operational, elevating overall starship integrity from **42.6% to 49.7%**.

---

**Signed by the Officers of Squadron Lovelace:**  
- **Lead Systems Architect:** *Muhammad Ibrahim*  
- **Communications Officer:** *Anas Asif Hussain Shaik*  
- **Data Specialist:** *Areej Ilyas*  
- **Security Sentinel:** *Arun Dev Valavath*  
*(Bridge Log Stardate 2026.11.13 — USSE Noosphere, Sector SEC-07-SGR)*
