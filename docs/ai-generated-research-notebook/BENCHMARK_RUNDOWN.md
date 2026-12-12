# 💫 Kuramoto Benchmark Rundown: Geometric Algebra, Lie-Group Integrators & Quantum Rotor vs. Adaptive RK45

> ⚠️ **AI-GENERATED CONTENT NOTICE:** This document was generated with AI assistance and requires independent verification before its claims are used in research.
>
> **Benchmark status:** Records carrying `metadata.legacy_status` were generated with single-run, mismatched coupling implementations and no high-precision reference or per-oscillator phase metric; retain them for provenance, not as comparable results. The revised runner writes schema version 2 with matched coupling contexts, seeded inputs, DOP853 reference errors, timing repeats, and Git provenance. The table below is generated from the canonical `data/benchmark/rigorous_results.json`; check its schema version and Git metadata before citing, and rerun after changing the benchmark code or settings. `scripts/data/benchmark/archive/rigorous_results_legacy.json` is archived for provenance, not a current result.

## 🔰 Executive Summary

This rundown describes selected numerical and architectural capabilities in the suite. Capability descriptions are not a substitute for reproducible benchmark evidence:
1. **Adaptive RK45 (`scipy.integrate.solve_ivp`)**: Classical angle-space baseline; the benchmark uses SciPy's Dormand-Prince RK45 method with either an explicit pairwise or mean-field right-hand side.
2. **High-Order Lie-Group Geometric Integrators (`kuramoto.solvers.rotor.RotorSolver`)**:
   - **4th-Order Runge-Kutta Munthe-Kaas (RKMK4)** and **5th-Order Dormand-Prince (DOPRI54)** are implemented as geometric rotor integration methods. Previously reported norm and time-reversal errors are not backed by a committed, reproducible benchmark artifact.
   - **Adaptive Rotor Schemes** include embedded error estimates and adaptive step-size control; reported acceptance ratios have not been independently reproduced here.
   - **Vectorized Mean-Field GA Solver** uses an $\mathcal{O}(N)$ mean-field calculation on a complete graph. The old $>4000\times$ speedup claim is withdrawn because its baseline used a different coupling algorithm.
3. **Quantum Rotor Solver & Qiskit Pipeline (`kuramoto.solvers.quantum_rotor.QuantumRotorSolver` & `kuramoto.quantum.circuit_gen`)**: The code generates parallel single-qubit phase rotations for its classical mean-field updates. The mean field is computed classically, no entangling gates are used for that update, and no quantum-hardware execution or end-to-end NISQ performance is established by this document.

---

## 1️⃣ Performance & Complexity Scaling

The configured sweep uses system sizes $N \in [50, 100, 200, 500]$, a final time of $T=2\,\mathrm{s}$, and time steps $\Delta t \in [0.05, 0.01]$. Pairwise runs are capped at $N=200$ to bound the cost; mean-field runs cover all configured sizes.

| Solver Architecture | Implemented update | Coupling path | Evidence status |
| :--- | :--- | :--- | :--- |
| **Adaptive RK45 (Classical)** | SciPy adaptive ODE integration | Pairwise or mean-field RHS in this benchmark | Timing and error are recorded in the matched sweep below |
| **Vectorized GA Rotor** | Fixed-step Euler rotor update | $\mathcal{O}(N)$ for complete-graph mean field | GA Euler is slower than RK45 for the tested settings; see matched-context results below |
| **Geometric RKMK4 / DOPRI54** | Lie-group rotor integration | Pairwise or optimized coupling path | No norm/time-reversal values asserted here |
| **Adaptive Rotor** | Embedded step-size control | Pairwise or optimized coupling path | No acceptance-ratio or error claim asserted here |
| **Quantum Rotor** | Single-qubit phase rotations with classical SCF | $\mathcal{O}(N)$ classical mean field | Circuit generation only; no hardware result asserted here |

### Matched-Method Benchmark Results

Run `uv run python scripts/rigorous_benchmarks.py` to generate the full sweep. The runner uses common seeded inputs, compares RK45 and GA Euler within pairwise and mean-field contexts, warms up before timing, records median `perf_counter` durations, and measures error against DOP853. Pairwise rows are limited to $N\leq 200$; compare speed and accuracy within a coupling context.

<!-- BEGIN GENERATED BENCHMARK RESULTS -->

| N | dt | Coupling path | RK45 median (s) | GA median (s) | RK45 / GA | RK45 max chordal | GA max chordal |
| ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: |
| 50 | 0.05 | pairwise | 0.0021856 | 0.0844677 | 0.0259x | 2.612e-05 | 2.707e-02 |
| 50 | 0.05 | mean_field | 0.0012526 | 0.0088235 | 0.142x | 2.612e-05 | 2.707e-02 |
| 50 | 0.01 | pairwise | 0.0021472 | 0.410383 | 0.00523x | 2.652e-05 | 5.560e-03 |
| 50 | 0.01 | mean_field | 0.0012892 | 0.0347675 | 0.0371x | 2.652e-05 | 5.560e-03 |
| 100 | 0.05 | pairwise | 0.0050991 | 0.1781 | 0.0286x | 1.763e-05 | 2.539e-02 |
| 100 | 0.05 | mean_field | 0.0013633 | 0.0153075 | 0.0891x | 1.763e-05 | 2.539e-02 |
| 100 | 0.01 | pairwise | 0.0056554 | 0.856743 | 0.0066x | 1.836e-05 | 5.220e-03 |
| 100 | 0.01 | mean_field | 0.0014171 | 0.0592291 | 0.0239x | 1.836e-05 | 5.220e-03 |
| 200 | 0.05 | pairwise | 0.0171189 | 0.35922 | 0.0477x | 2.354e-05 | 1.839e-02 |
| 200 | 0.05 | mean_field | 0.0015769 | 0.0315522 | 0.05x | 2.354e-05 | 1.839e-02 |
| 200 | 0.01 | pairwise | 0.0169596 | 1.7165 | 0.00988x | 2.500e-05 | 3.783e-03 |
| 200 | 0.01 | mean_field | 0.0016227 | 0.116864 | 0.0139x | 2.500e-05 | 3.783e-03 |
| 500 | 0.05 | mean_field | 0.0021143 | 0.11535 | 0.0183x | 1.218e-05 | 7.928e-03 |
| 500 | 0.01 | mean_field | 0.0022751 | 0.423324 | 0.00537x | 1.225e-05 | 1.625e-03 |

<!-- END GENERATED BENCHMARK RESULTS -->

---

## 2️⃣ Lie-Group Geometric Integrators & Adaptive Schemes

The suite implements high-order geometric numerical integration on the Cartesian product Lie group $\operatorname{Spin}(n)^N \cong \bigotimes_{i=1}^N \operatorname{Cl}_{n,0}(\mathbb{R})$ in `src/kuramoto/solvers/rotor.py`.

### A. Runge-Kutta Munthe-Kaas 4th-Order (RKMK4)
RKMK4 evaluates 4 stages directly on the Lie algebra $\mathfrak{g} = \mathfrak{spin}(n)^{\oplus N} \cong (\bigwedge^2 \mathbb{R}^n)^N$ without coordinate singularities or angle unwrapping:
- **Stage 1**: $\omega_1 = \Omega(y_0, K)$
- **Stage 2**: $y_1 = y_0 \exp\left(-\frac{\Delta t}{4} \omega_1 B\right), \quad \omega_2 = \Omega(y_1, K)$
- **Stage 3**: $y_2 = y_0 \exp\left(-\frac{\Delta t}{4} \omega_2 B\right), \quad \omega_3 = \Omega(y_2, K)$
- **Stage 4**: $y_3 = y_0 \exp\left(-\frac{\Delta t}{2} \omega_3 B\right), \quad \omega_4 = \Omega(y_3, K)$
- **Update**: $y_{\text{next}} = y_0 \exp\left(-\frac{\Delta t}{2} \left[\frac{\omega_1 + 2\omega_2 + 2\omega_3 + \omega_4}{6}\right] B\right)$

### B. Dormand-Prince 5(4) (DOPRI54) with FSAL Velocity Caching
The 5th-order embedded pair provides local extrapolation on $\operatorname{Spin}(n)^N$:
- **First-Same-As-Last (FSAL)**: Evaluates stage 7 at the accepted state $y_5$, reusing it as stage 1 $\omega_1$ for the subsequent step, reducing costly bivector field evaluations from 7 to 6 per accepted step.
- **Intrinsic Lie-Algebra Error Estimation**:
  $$\text{LTE} = \Delta t \left\| \sum_{i=1}^7 (b_i^{(5)} - b_i^{(4)}) \omega_i \right\|_\infty$$
- **Step Controller**: $\Delta t_{\text{next}} = \Delta t \cdot \operatorname{clamp}\left(0.9 \left(\frac{\text{tol}}{\text{LTE} + \epsilon}\right)^{1/5}, 0.2, 5.0\right)$.

### C. Embedded Euler-Heun 2(1) Adaptive Scheme
- **Predictor (Order 1)**: $y_{\text{trial}} = y_0 \exp\left(-\frac{\Delta t}{2} \omega_1 B\right)$
- **Corrector (Order 2)**: $y_{\text{next}} = y_0 \exp\left(-\frac{\Delta t}{2}\left[\frac{\omega_1 + \omega_2}{2}\right] B\right)$
- **LTE Estimator**: $\text{LTE} = \frac{\Delta t}{4} \|\omega_2 - \omega_1\|_\infty$ with controller scaling $\Delta t \propto \text{tol}^{1/2}$.

---

## 3️⃣ Time-Reversibility & Sanity Check Diagnostics

The verification notebook describes intended long-time checks ($T = 50\,\mathrm{s}$, $N = 20$, $K = 0.6$) for structural invariants, roundtrip reconstruction error, and gauge symmetry. These settings and checks are illustrative only until the notebook outputs are exported and reproducible:

The previously listed 13-row diagnostic table and “12/12” result are not retained as verified results: the notebook's saved outputs were not exported to a reproducible data artifact. Re-run and export each diagnostic before publishing measured values or PASS statuses. The historical time-reversal figures, when reproduced, should be described as dimensionless phase errors (not time units).

---

## 4️⃣ Quantum Rotor Solver & Qiskit Implementations

The suite implements the **Quantum Rotor Solver** (`src/kuramoto/solvers/quantum_rotor.py`) and circuit generator (`src/kuramoto/quantum/circuit_gen.py`). The solver's mean-field is a classical calculation; circuit generation is not evidence of hardware execution or quantum speedup.

### A. Idealized Parallel Gate Layer
For complete-graph mean-field systems, the instantaneous effective torque on oscillator $j$ is:
$$\dot{\theta}_j(t) = \omega_j + K R(t) \sin(\psi(t) - \theta_j(t))$$
where $R(t)e^{i\psi(t)} = \frac{1}{N}\sum_k e^{i\theta_k(t)}$ is the classical mean field.

After that field has been computed classically, the generated update can be represented with simultaneous single-qubit rotations:
$$U_j(\Delta t) = R_Z\left(\dot{\theta}_j \Delta t\right) = \exp\left(-i \frac{\dot{\theta}_j \Delta t}{2} \sigma_z\right)$$
These independent gates form one layer in an idealized gate-depth count, with width $N$. This describes only the generated gate layer: it excludes the classical mean-field computation and data access, state preparation, measurement, hardware connectivity, and other end-to-end costs. No hardware run or constant-depth full simulation is established here.

### B. Supported Numerical Schemes

The `QuantumRotorSolver` provides three selectable numerical schemes for step integration:

1. **`scheme="statevector"` (Ideal Unitary Evolution):**
   - Computes the deterministic phase update for the assumed classical SCF field, without shot noise.
   - This is not a ground-truth trajectory for the full coupled system or a hardware result.
2. **`scheme="expectation"` (Exact Pauli Observables):**
   - Computes Pauli expectation values analytically from the classically updated phases.
   - This scheme is deterministic and does not constitute an independent hardware measurement.
3. **`scheme="shot_sampling"` (Finite Projective Tomography):**
   - Samples synthetic $X$- and $Y$-basis outcomes using the configured shot budget.
   - The current benchmark does not report accuracy measurements for this scheme or results from quantum hardware.

### C. Qiskit & OpenQASM 2.0 Integration
The circuit generation layer outputs standard OpenQASM 2.0 and native `qiskit.QuantumCircuit` layers:
```qasm
OPENQASM 2.0;
include "qelib1.inc";
qreg q[4];

// Parallel single-qubit update; mean field computed classically
rz(0.041203) q[0];
rz(0.052841) q[1];
rz(-0.038102) q[2];
rz(0.061099) q[3];
```

---

## 5️⃣ Numerical Accuracy & Precision Benchmarks

The old accuracy rows are withdrawn: their reference was not sufficiently tighter than the methods under test, and several rows have no committed supporting data. The regenerated sweep records order-parameter RMSE and maximum chordal phase error against a DOP853 reference (`rtol=1e-11`, `atol=1e-12`) in `data/benchmark/rigorous_results.json`; it does not benchmark quantum shot sampling. The table above summarizes median timings and maximum chordal error from that JSON.

---

## 6️⃣ Key Architectural Takeaways

1. **Geometric integration:** Rotor methods encode rotations on a unit-norm manifold; numerical preservation and convergence should be supported by targeted tests and exported diagnostics.
2. **Adaptive methods:** The implementation includes embedded error estimation and step-size control; performance and acceptance statistics are not claimed here.
3. **Mean-field scaling:** The complete-graph fast path computes the coupling in $\mathcal{O}(N)$ work, but the measured GA Euler implementation was slower than RK45 for the tested settings; see the matched-method results above.
4. **Quantum circuit generation:** Parallel single-qubit rotations give a shallow gate layer in the generated representation, while the mean-field calculation remains classical; no hardware performance is claimed.

---

## 🎁 Deliverables & Associated Artifacts

- **Lie-Group Geometric Solvers**: `src/kuramoto/solvers/rotor.py` (`step_rkmk4`, `step_dopri54`, `step_adaptive_dopri54`, `step_predictor_corrector`)
- **Core Quantum Solver**: `src/kuramoto/solvers/quantum_rotor.py`
- **Circuit Synthesis**: `src/kuramoto/quantum/circuit_gen.py`
- **Unit & Invariant Tests**: `tests/test_ga_rotor_invariants.py`, `tests/test_quantum_rotor_solver.py`
- **Interactive Demonstrations & Sanity Checks**:
  - `../../notebooks/verification-infrastructure/sanity_checks.ipynb`: diagnostic notebook; its historical checks are not counted as verified benchmark results until outputs are exported and reproducible.
  - `notebooks/ai_generated/qiskit_hybrid_kuramoto_pipeline.ipynb`: Qiskit circuit construction, scheme comparison, and shot noise tomography.
  - `../../notebooks/verification-infrastructure/failure_modes.ipynb`: Failure mode diagnostics, stability boundaries, and rotor under-resolution tests.

---

*Generated by the Kuramoto Benchmark Suite Validation Engine* (Junie & Eigenscribe)

*Date Created: 2026-10-10*  
*Last Updated: 2026-12-12*
