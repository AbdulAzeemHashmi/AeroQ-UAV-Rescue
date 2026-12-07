# Quantum Mission Optimization Formulation

## 1. Problem Statement

Given a set of eligible UAVs $D = \{1, \dots, m\}$ and active rescue targets $T = \{1, \dots, n\}$, assign each target to at most one eligible drone while maximizing rescue value and minimizing travel time, energy cost, and hazard exposure.

## 2. Decision Variables

For each compatible drone-target pair $(d, t) \in E \subseteq D \times T$ (pre-filtered for operational eligibility, sensor compatibility, and minimum battery feasibility):

$$x_{d,t} \in \{0, 1\}$$

where $x_{d,t} = 1$ if drone $d$ is assigned to target $t$, and $0$ otherwise.

Pre-filtering incompatible pairs (e.g., offline drones, thermal-required targets without thermal sensor, or insufficient battery for round-trip + reserve) reduces qubit count to $|E| \in [4, 12]$, keeping QAOA statevector/Aer simulation tractable and honest.

## 3. Linear Objective

For each valid pair $(d, t) \in E$, define the net assignment cost $c_{d,t}$:

$$c_{d,t} = w_{\text{time}} \cdot \hat{\tau}_{d,t} + w_{\text{energy}} \cdot \hat{e}_{d,t} + w_{\text{risk}} \cdot \hat{r}_{d,t} - w_{\text{priority}} \cdot \hat{p}_t - w_{\text{health}} \cdot \hat{h}_d$$

where all terms are normalized to $[0, 1]$:
- $\hat{\tau}_{d,t}$: normalized estimated travel time
- $\hat{e}_{d,t}$: normalized round-trip energy consumption
- $\hat{r}_{d,t}$: normalized route hazard risk
- $\hat{p}_t$: normalized target priority
- $\hat{h}_d$: normalized drone health score

We minimize $\sum_{(d,t) \in E} c_{d,t} x_{d,t}$.

## 4. Constraints & QUBO Penalty Formulation

1. **Single-Drone-Per-Target Coverage (Exact-One or At-Most-One):**
   Each target $t$ should be assigned to exactly one drone (or at most one if $|D| < |T|$):
   $$P_1 \sum_{t \in T} \left(\sum_{d : (d,t) \in E} x_{d,t} - 1\right)^2$$
   Using $P_1 > \max_{(d,t)} |c_{d,t}| + \epsilon$ guarantees that covering a target is always preferred over leaving it uncovered when a feasible assignment exists, and penalizes double-assignment ($>1$ drone on same target).

2. **Drone Mission Capacity (At-Most-One Target per Drone in single-wave dispatch):**
   For each drone $d \in D$, if it has $>1$ candidate targets, penalize assigning $>1$ target simultaneously:
   $$P_2 \sum_{d \in D} \sum_{\substack{t_1 < t_2 \\ (d,t_1),(d,t_2) \in E}} x_{d,t_1} x_{d,t_2}$$
   where $P_2 = P_1$ ensures a drone is not overloaded with two targets in the same dispatch wave.

3. **Battery Reserve & Sensor Compatibility:**
   Enforced via hard pre-filtering of $E$ and explicit post-decoding feasibility verification (`result_validator.py`). Any sampled bitstring that violates target uniqueness, drone capacity, battery reserve, or sensor requirements is flagged as `INFEASIBLE`—never silently labeled optimal.

## 5. QAOA Execution & Classical Baselines

- **QUBO -> Ising:** Converted via `qiskit_optimization.converters.QuadraticProgramToQubo` and `.to_ising()`.
- **Circuit:** `QAOAAnsatz` with `reps = p` (default $p=2$), parameterized $(\gamma, \beta)$ optimized via `COBYLA` or `SPSA` using Qiskit `StatevectorSampler` or `AerSimulator` (noiseless or depolarizing/readout noise model).
- **Baselines:**
  1. **Exact Enumeration** (brute-force over $2^{|E|}$ bitstrings for $|E| \le 14$) — provides true global optimum for benchmarking.
  2. **Greedy Assignment** — sorts pairs by $c_{d,t}$ and assigns greedily.
  3. **Simulated Annealing** — classical stochastic QUBO solver for heuristic comparison.
