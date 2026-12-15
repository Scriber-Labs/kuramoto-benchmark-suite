# 💫 Kuramoto Benchmark Rundown: Geometric Algebra, Lie-Group Integrators & Quantum Rotor vs. Adaptive RK45

> ⚠️ **AI-GENERATED CONTENT NOTICE:** This document was generated with AI assistance and requires independent verification before its claims are used in research.
>
> **Benchmark status:** Records carrying `metadata.legacy_status` were generated with single-run, mismatched coupling implementations and no high-precision reference or per-oscillator phase metric; retain them for provenance, not as comparable results. The revised runner writes schema version 3 with seeded inputs, DOP853 reference errors, warm-up/median timing, Git provenance, and explicit RK45, GA Euler, and RKMK4 methods in matched coupling contexts. The GA mean-field path is `vectorized_geometric`; the sweep sets `ENFORCE_NYQUIST=False` to keep its requested time steps unchanged. Outside the sweep, the default 1-rad phase-increment cap is stricter than the corrected $\pi/rate$ angular-frequency bound and therefore active; the earlier 0.5-rad threshold does not apply after the unit correction. The table below is generated from the canonical `data/benchmark/rigorous_results.json`; verify its schema and Git metadata before citing, and rerun after changing benchmark code or settings. `scripts/data/benchmark/archive/rigorous_results_legacy.json` is archived for provenance, not a current result.

## 🔰 Executive Summary

This rundown describes selected numerical and architectural capabilities in the suite. Capability descriptions are not a substitute for reproducible benchmark evidence:
1. **Adaptive RK45 (`scipy.integrate.solve_ivp`)**: Classical angle-space baseline; the benchmark uses SciPy's Dormand-Prince RK45 method with either an explicit pairwise or mean-field right-hand side.
2. **High-Order Lie-Group Geometric Integrators (`kuramoto.solvers.rotor.RotorSolver`)**:
   - RKMK4 and DOPRI54 are implemented as geometric rotor integration methods. The 2D RKMK4 path is fourth-order for commutative phase dynamics; a seeded DOP853 comparison measures approximately second-order convergence for both methods in one 3D $S^2$ case. This does not establish their order for all inputs, and norm preservation is separate from phase accuracy.
   - **Adaptive Rotor Schemes** include embedded error estimates and adaptive step-size control; reported acceptance ratios have not been independently reproduced here.
   - **Vectorized Mean-Field GA Solver** uses `vectorized_geometric` and an $\mathcal{O}(N)$ complete-graph field calculation. The old $>4000\times$ speedup claim is withdrawn; current timings are limited to the exact methods and contexts shown below.
3. **Quantum Rotor Solver & Qiskit Pipeline (`kuramoto.solvers.quantum_rotor.QuantumRotorSolver` & `kuramoto.quantum.circuit_gen`)**: The code generates parallel single-qubit phase rotations for its classical mean-field updates. The mean field is computed classically, no entangling gates are used for that update, and no quantum-hardware execution or end-to-end NISQ performance is established by this document.

---

## 1️⃣ Performance & Complexity Scaling

The configured sweep uses system sizes $N \in [50, 100, 200, 500]$, a final time of $T=2\,\mathrm{s}$, and time steps $\Delta t \in [0.05, 0.01]$. Pairwise runs are capped at $N=200$ to bound the cost; mean-field runs cover all configured sizes. Automatic Nyquist/phase-cap substepping is disabled in this benchmark, as recorded in JSON metadata.

| Solver Architecture | Implemented update | Coupling path | Evidence status |
| :--- | :--- | :--- | :--- |
| **Adaptive RK45 (Classical)** | SciPy adaptive ODE integration | Pairwise or mean-field RHS in this benchmark | Timing and error are recorded in the matched sweep below |
| **Vectorized GA Rotor** | Fixed-step Euler rotor update (`vectorized_geometric`) | $\mathcal{O}(N)$ for complete-graph mean field | Timed against RK45 and RKMK4 in matched contexts below |
| **Geometric RKMK4 / DOPRI54** | Lie-group rotor integration | Pairwise or optimized coupling path | RKMK4 is included in the sweep; 3D order evidence is a separate convergence test |
| **Adaptive Rotor** | Embedded step-size control | Pairwise or optimized coupling path | No acceptance-ratio or error claim asserted here |
| **Quantum Rotor** | Single-qubit phase rotations with classical SCF | $\mathcal{O}(N)$ classical mean field | Circuit generation only; no hardware result asserted here |

### Matched-Method Benchmark Results

Run `uv run python scripts/rigorous_benchmarks.py` to generate the full sweep. The runner uses common seeded inputs, compares RK45, GA Euler, and RKMK4 within pairwise and mean-field contexts, warms up before timing, records median `perf_counter` durations, and measures error against DOP853. Pairwise rows are limited to $N\leq 200$; compare timing and error within a coupling context. A local run on a dirty worktree records `git_dirty: true` and is not clean-commit provenance.

<!-- BEGIN GENERATED BENCHMARK RESULTS -->

| N | dt | Coupling path | RK45 median (s) | GA Euler median (s) | RKMK4 median (s) | RK45 / GA Euler | RK45 / RKMK4 | RK45 max chordal | GA Euler max chordal | RKMK4 max chordal |
| ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 50 | 0.05 | pairwise | 0.0024043 | 0.0851794 | 0.0084192 | 0.0282x | 0.286x | 1.209e-05 | 2.894e-02 | 3.255e-08 |
| 50 | 0.05 | mean_field | 0.001272 | 0.0037213 | 0.0083451 | 0.342x | 0.152x | 1.209e-05 | 2.894e-02 | 3.255e-08 |
| 50 | 0.01 | pairwise | 0.0023867 | 0.425187 | 0.0327092 | 0.00561x | 0.073x | 1.209e-05 | 5.908e-03 | 5.453e-11 |
| 50 | 0.01 | mean_field | 0.0013696 | 0.0098645 | 0.0324405 | 0.139x | 0.0422x | 1.209e-05 | 5.908e-03 | 5.453e-11 |
| 100 | 0.05 | pairwise | 0.0054431 | 0.170598 | 0.0106489 | 0.0319x | 0.511x | 4.216e-05 | 2.085e-02 | 4.343e-08 |
| 100 | 0.05 | mean_field | 0.0013827 | 0.0059202 | 0.0107694 | 0.234x | 0.128x | 4.216e-05 | 2.085e-02 | 4.343e-08 |
| 100 | 0.01 | pairwise | 0.0056053 | 0.865139 | 0.0359505 | 0.00648x | 0.156x | 4.317e-05 | 4.260e-03 | 1.095e-10 |
| 100 | 0.01 | mean_field | 0.0015395 | 0.0125023 | 0.0361161 | 0.123x | 0.0426x | 4.317e-05 | 4.260e-03 | 1.095e-10 |
| 200 | 0.05 | pairwise | 0.0230458 | 0.368387 | 0.0156675 | 0.0626x | 1.47x | 2.030e-05 | 1.519e-02 | 5.367e-08 |
| 200 | 0.05 | mean_field | 0.0019033 | 0.0107604 | 0.0161521 | 0.177x | 0.118x | 2.030e-05 | 1.519e-02 | 5.367e-08 |
| 200 | 0.01 | pairwise | 0.0238298 | 1.77472 | 0.0462101 | 0.0134x | 0.516x | 2.076e-05 | 3.120e-03 | 1.325e-10 |
| 200 | 0.01 | mean_field | 0.0020228 | 0.0182082 | 0.0451051 | 0.111x | 0.0448x | 2.076e-05 | 3.120e-03 | 1.325e-10 |
| 500 | 0.05 | mean_field | 0.0022801 | 0.0230115 | 0.0292162 | 0.0991x | 0.078x | 4.206e-05 | 5.552e-03 | 1.631e-08 |
| 500 | 0.01 | mean_field | 0.002517 | 0.0347783 | 0.0687129 | 0.0724x | 0.0366x | 4.206e-05 | 1.128e-03 | 9.422e-11 |

<!-- END GENERATED BENCHMARK RESULTS -->

---

## 2️⃣ Lie-Group Geometric Integrators & Adaptive Schemes

The suite implements high-order geometric numerical integration on the Cartesian product Lie group $\operatorname{Spin}(n)^N \cong \bigotimes_{i=1}^N \operatorname{Cl}_{n,0}(\mathbb{R})$ in `src/kuramoto/solvers/rotor.py`.

### A. Runge-Kutta Munthe-Kaas (RKMK4)
In the commutative 2D phase case, the implemented four-stage update is equivalent to classical RK4 in $\theta$:
- **Stage 1**: $\omega_1 = \Omega(y_0, K)$
- **Stage 2**: $y_1 = y_0 \exp\left(-\frac{\Delta t}{4} \omega_1 B\right), \quad \omega_2 = \Omega(y_1, K)$
- **Stage 3**: $y_2 = y_0 \exp\left(-\frac{\Delta t}{4} \omega_2 B\right), \quad \omega_3 = \Omega(y_2, K)$
- **Stage 4**: $y_3 = y_0 \exp\left(-\frac{\Delta t}{2} \omega_3 B\right), \quad \omega_4 = \Omega(y_3, K)$
- **Update**: $y_{\text{next}} = y_0 \exp\left(-\frac{\Delta t}{2} \left[\frac{\omega_1 + 2\omega_2 + 2\omega_3 + \omega_4}{6}\right] B\right)$

In 3D, bivector generators do not commute. The current RKMK4 and DOPRI54 stage blends omit inverse-dexp corrections; the reproducible test in `tests/test_ga_rotor_invariants.py` measures slopes about 1.99, 2.00, and 2.00 for both methods at $N=4$, $K=0.8$, seed 27, $T=0.4$, and $\Delta t=0.1, 0.05, 0.025, 0.0125$. Do not claim fourth- or fifth-order convergence on $S^2$ from the method names or this single test.

### B. Dormand-Prince 5(4) (DOPRI54) with FSAL Velocity Caching
The implementation provides an embedded pair and local error estimate on rotor states. The 3D fixed-step convergence test above measures second order for its tested case; the nominal fifth-order tableau does not establish fifth-order convergence on noncommuting $S^2$ dynamics:
- **First-Same-As-Last (FSAL)**: Evaluates stage 7 at the accepted state $y_5$, reusing it as stage 1 $\omega_1$ for the subsequent step, reducing costly bivector field evaluations from 7 to 6 per accepted step.
- **Intrinsic Lie-Algebra Error Estimation**:
  $$\text{LTE} = \Delta t \left\| \sum_{i=1}^7 (b_i^{(5)} - b_i^{(4)}) \omega_i \right\|_\infty$$
- **Step Controller**: $\Delta t_{\text{next}} = \Delta t \cdot \operatorname{clamp}\left(0.9 \left(\frac{\text{tol}}{\text{LTE} + \epsilon}\right)^{1/5}, 0.2, 5.0\right)$.

### C. Embedded Euler-Heun (nominal 2(1)) Adaptive Scheme
The predictor/corrector tableau is second-order for the commutative 2D phase case. Its order for noncommuting 3D dynamics has not been measured; rotor-norm preservation alone is not evidence of second-order convergence on $S^2$.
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
3. **Mean-field scaling:** The complete-graph fast path computes the coupling in $\mathcal{O}(N)$ work. Use the regenerated matched-method table above for current timing; it does not establish equal-accuracy speedup.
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
