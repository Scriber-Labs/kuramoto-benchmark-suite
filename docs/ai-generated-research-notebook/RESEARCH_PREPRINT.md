# 💫 Geometric Algebra Formulation of Kuramoto Synchronization

> ⚠️ **AI-GENERATED CONTENT NOTICE:** This research preprint was drafted with the assistance of an AI (Junie). It is intended as a starting point for human-led academic writing. The author (L. Shriver) intends to refine this draft into a preprint using their own words and technical understanding.

## A Bivector Torque Implementation in $\operatorname{Cl}_{2,0}(\mathbb{R})$

**Author:** L. Shriver  
**Collaborator:** Junie (AI Assistant)  
**Date:** October 2026  
**Status:** Working draft; not submission-ready. Claims require human review against the cited code and artifacts.

---

### 1. Abstract
We describe a reproducible Geometric Algebra (GA) implementation of Kuramoto synchronization using rotors in $\operatorname{Cl}_{2,0}(\mathbb{R})$ and $\operatorname{Cl}_{3,0}(\mathbb{R})$. The repository includes matched RK45, GA Euler, and RKMK4 benchmark paths, plus a DOP853-referenced convergence test for 3D rotor methods. In the configured sweep GA Euler is slower and less accurate than RK45; the results do not establish a solver-family speed or accuracy advantage. Circuit-generation and diagnostic capabilities are described separately from hardware results or unexported measurements.

---

### 2. Mathematical Derivation

#### 2.1 Rotor Representation
In the standard Kuramoto model, the state of $N$ oscillators is given by phases $\theta_i \in [0, 2\pi)$. In the GA framework, we map each phase to a rotor $R_i$ in the plane defined by bivector $B = \mathbf{e}_1 \mathbf{e}_2$:
$$R_i = \exp\left(-\frac{B \theta_i}{2}\right) = \cos\left(\frac{\theta_i}{2}\right) - B \sin\left(\frac{\theta_i}{2}\right)$$
This rotor acts on a reference vector $\mathbf{e}_1$ to produce an orientation vector $\mathbf{u}_i$:
$$\mathbf{u}_i = R_i \mathbf{e}_1 \tilde{R}_i = \cos(\theta_i)\mathbf{e}_1 + \sin(\theta_i)\mathbf{e}_2$$
On $S^1$, a phase-space solver evolves an unconstrained angle and has no unit-vector norm invariant to lose. The norm-drift motivation applies to vector embeddings on $S^2$, not to the scalar phase representation.

#### 2.1.1 Lie-Group Integration Methods
The 2D RKMK4 update is classical RK4 in the commuting phase variable. For noncommuting 3D stages, the current RKMK4 and DOPRI54 implementations omit inverse-dexp corrections; the seeded DOP853 step-halving test measures approximately second-order convergence for both methods in one $S^2$ case. This is method evidence, not a baseline comparison or a universal order guarantee.

#### 2.1.2 Polarization Field and Wedge-Product Torque
The classical evolution equation is:
$$\frac{d\theta_i}{dt} = \omega_i + \frac{K}{N} \sum_{j=1}^{N} \sin(\theta_j - \theta_i)$$
We observe that the wedge product of two orientation vectors $\mathbf{u}_j$ and $\mathbf{u}_i$ yields a bivector proportional to the sine of their phase difference:
$$\mathbf{u}_j \wedge \mathbf{u}_i = \sin(\theta_i - \theta_j) B = -\sin(\theta_j - \theta_i) B$$
Projecting this onto the rotation plane bivector $B$ (where $B \cdot B = -1$):
$$(\mathbf{u}_j \wedge \mathbf{u}_i) \cdot B = \sin(\theta_j - \theta_i)$$
Thus, the collective interaction term can be rewritten using the mean orientation vector $\mathbf{u}_{mean} = \frac{1}{N} \sum_j \mathbf{u}_j$:
$$\frac{1}{N} \sum_{j=1}^{N} \sin(\theta_j - \theta_i) = (\mathbf{u}_{mean} \wedge \mathbf{u}_i) \cdot B$$

#### 2.1.3 Rotor Evolution and Complete-Graph Mean Field
With $B\cdot B=-1$, the code's bivector convention gives the generator
$$\Omega_{i, \text{total}} = \omega_i B - K(\mathbf{u}_{mean} \wedge \mathbf{u}_i).$$
Projecting onto $B$ yields the standard attractive phase equation $\dot{\theta}_i=\omega_i+K[(\mathbf{u}_{mean}\wedge\mathbf{u}_i)\cdot B]$.

For a complete graph, the mean orientation vector can be computed once per step in $\mathcal{O}(N)$ work; the complete-graph shortcut is not a reduction for arbitrary sparse networks. The benchmark's mean-field GA Euler path is `vectorized_geometric`.

The complete-graph mean-field identity is an exact rewriting of all-to-all coupling, not evidence that the full end-to-end computation is sublinear. Runtime and error measurements are reported in Section 4; they are not equal-accuracy comparisons.

The rotor $R_i$ then evolves according to the geometric equation:
$$\frac{dR_i}{dt} = -\frac{1}{2} \Omega_{i, \text{total}} R_i$$
For a small time step $\Delta t$, the update is:
$$R_i(t + \Delta t) = \exp\left(-\frac{\Omega_{i, \text{total}} \Delta t}{2}\right) R_i(t)$$

#### 2.1.4 Extension to $S^2$ (The Lohe Model)
The rotor representation also describes 3D orientations on $S^2$, using $\operatorname{Cl}_{3,0}(\mathbb{R})$ and a rotor $R_i$ (quaternion) for each unit vector $\mathbf{u}_i \in \mathbb{R}^3$.

The 3D interaction torque is $T_i=K(\mathbf{u}_{mean}\wedge\mathbf{u}_i)$, and the generator is $\Omega_{i,\text{total}}=B_{\omega,i}-T_i$. The exponential update preserves rotor norm, but that structural invariant does not establish a method's convergence order or accuracy.

**Numerical Verification:** The repository now includes a DOP853-referenced step-halving test for the 3D RKMK4 and DOPRI54 updates. It does not establish global synchronization or a universal convergence order; the earlier numerical claim that $R$ rises above 0.95 is withdrawn because no corresponding reproducible artifact is committed.

#### 2.1.5 Fibonacci Frequencies and Quasi-Periodic Splitting
A separate experimental mode initializes frequencies from consecutive Fibonacci ratios $\omega_k = \omega_0 \frac{F_{k+1}}{F_k}$, representing convergents to the golden ratio $\phi = \frac{1+\sqrt{5}}{2}$.

The integration scheme can alternate between intrinsic and interaction bivectors following a binary Fibonacci word. This splitting is independent of the coprime sampler and is not evidence that the sequence minimizes secular drift.

### 2.2 Numerical Baselines
The phase-space baseline is SciPy RK45 (`run_rk45`, `rtol=10^{-6}`, `atol=10^{-9}`). DOP853 (`rtol=10^{-11}`, `atol=10^{-12}`) supplies a tighter numerical reference, not exact physical ground truth. The benchmark compares RK45, GA Euler, and RKMK4 on shared seeded initial conditions and reports the method/context details in Section 4.

---

### 3. Metric Tests and Diagnostics

The repository contains utilities and tests for several diagnostics, but most historical numeric values in this draft have no committed, reproducible export and are withdrawn:

1. **Energy and phase-space diagnostics:** Energy-drift and contraction helpers exist, but this draft does not claim the previously listed $10^{-13}$ values as current benchmark results.
2. **$U(1)$ invariance:** The phase-shift invariance test supports the order-parameter result; historical potential-drift numbers are not cited without an exported artifact.
3. **Time reversal:** The DOPRI54 test checks a one-second forward/reverse trajectory with chordal phase discrepancy below $10^{-12}$. The separate 50-second RKMK4 test checks finite output and shape only; it does not establish a 50-second error bound.
4. **Fibonacci splitting and spectral diagnostics:** Implementations and walkthroughs exist, but this draft does not claim that splitting suppresses secular drift or that PSD agreement has a particular numerical value.
5. **Spherical-vector RK45 control:** `test_euclidean_rk45_vector_trajectory_can_drift_off_s2` integrates a constant angular-velocity vector field without projection and measures norm drift. It demonstrates that Euclidean RK45 need not preserve $|\mathbf{u}|=1$; it is not a coupled-Kuramoto accuracy comparison.
6. **Angular-rate resolution:** `RotorSolver` applies the bound $\min(\pi/r_{\max},\delta\theta/r_{\max})$ when enabled. This is a temporal-resolution heuristic, not a stability guarantee; with the default $\delta\theta=1$ rad, the phase cap is active. The benchmark sweep disables automatic substepping and records that choice in its metadata.

---

### 4. Results (Benchmark)

The current benchmark is the schema-3 artifact `data/benchmark/rigorous_results.json`, generated by `scripts/rigorous_benchmarks.py`. It uses $N\in\{50,100,200,500\}$, $T=2$, $K=1.5$, seed 27, $\Delta t\in\{0.05,0.01\}$, one warm-up and the median of three timing repeats. Pairwise rows stop at $N=200$; mean-field rows extend to $N=500$. DOP853 is a numerical reference, not physical ground truth.

At $N=50$, $\Delta t=0.01$, mean-field context, the current run's median runtimes are about 1.37 ms (RK45), 9.86 ms (GA Euler), and 32.44 ms (RKMK4); maximum chordal errors are about $1.21\times10^{-5}$, $5.91\times10^{-3}$, and $5.45\times10^{-11}$. These are not equal-accuracy timings. In all 14 configured rows GA Euler is slower and has larger phase error than RK45. RKMK4 has different timing and error behavior; the table in `docs/ai-generated-research-notebook/BENCHMARK_RUNDOWN.md` provides the full results. Its metadata currently records `git_dirty: true`, so it is not clean-commit provenance.

#### 4.1 Energy and Synchronization
Energy and synchronization observables are available in the repository, but no current exported benchmark here establishes monotone energy decay or a negative phase-space contraction rate for the sweep. Such claims require a reproducible parameter-specific artifact.

---

### 5. The Quantum Bridge: SCF Linearization and Circuit Depth

A classical Self-Consistent Field (SCF) calculation rewrites the complete-graph phase update using:
$$\frac{d\theta_i}{dt} = \omega_i + K R(t) \sin(\psi(t) - \theta_i)$$
where $R(t)e^{i\psi(t)}$ is the classical order parameter. This calculation is performed classically in the current implementation.

#### 5.1 Parallel Phase Gates
In the quantum mapping, each oscillator is represented by a qubit state $|\psi_i\rangle = \frac{1}{\sqrt{2}}(|0\rangle + e^{i\theta_i}|1\rangle)$. The evolution is driven by a time-dependent Hamiltonian:
$$H_{\text{eff}}(t) = \sum_{i=1}^{N} \frac{\Omega_i(t)}{2} Z_i$$
where $Z_i$ is the Pauli-Z operator. Because $H_{\text{eff}}(t)$ contains only single-qubit terms, the evolution operator factors into parallel rotation gates:
$$U(t, \Delta t) = \bigotimes_{i=1}^{N} R_z(\Omega_i(t) \Delta t)_i$$
After the mean field and update angles are computed classically, the independent gates can be represented as one idealized layer of width $N$. Circuit generation alone does not demonstrate constant-depth end-to-end simulation, hardware execution, or quantum speedup; classical mean-field work, state preparation, data movement, and measurement are outside that gate-layer count.

#### 5.2 Discrete Rotor Synthesis & Operational Accessibility
When mapping continuous rotor updates onto discrete quantum instruction sets or sub-Nyquist coprime sampling grids, target phases are synthesized from discrete generator rotors $R_m = \exp(-B\pi/m)$ and $R_n = \exp(-B\pi/n)$ with $\gcd(m, n) = 1$. While the unrestricted Bézout relation $nx + my = 1$ requires inverse operations ($x$ or $y < 0$), physical operational accessibility often restricts execution to forward-only gates ($x, y \in \mathbb{Z}_{>0}$). Leveraging the periodic manifold topology $R(\theta + 2\pi) = R(\theta)$ enables exact synthesis via the modular Diophantine equation:
$$nx + my = 1 + kmn \quad (k \ge 1)$$
This formulation guarantees strictly positive integer solutions for all coprime pairs $m, n > 1$ (e.g., $R(2\pi/77) = R_7^2 R_{11}^8$), establishing an algebraic bridge between mathematical reversibility and forward-only quantum gate synthesis.

---

---

### 6. Numerical Analysis: Stability, Consistency, and Convergence

For a nonlinear system like the Kuramoto model, understanding the numerical properties of the integration scheme is critical for ensuring that the results are not artifacts of the discretization.

#### 6.1 Consistency and Lie-Group Integrators
Geometric Euler is first-order in time and its exponential update preserves rotor norm. On $S^1$, RKMK4 reduces to classical RK4 in the commuting angle variable. On $S^2$, current RKMK4 and DOPRI54 stages omit inverse-dexp corrections; the committed step-halving test measures approximately second-order convergence for one seeded case, not their nominal fourth- or fifth-order in general. Norm preservation is not an accuracy estimate.

#### 6.2 Stability
The code's angular-rate resolution estimate is $r_{\max}=\max_i\|\omega_i\|+|K|\max_i\sum_j|A_{ij}|/N$ (with the scalar absolute value in 2D). When enabled, it limits $\Delta t$ to $\min(\pi/r_{\max},\delta\theta/r_{\max})$. This is a Nyquist-inspired resolution heuristic, not a formal explicit-Euler stability bound; the benchmark sets `ENFORCE_NYQUIST=false` so its configured steps are retained.

#### 6.3 Convergence
The benchmark compares against a tighter DOP853 numerical reference, not an exact physical ground truth. At $N=50$, mean-field GA Euler maximum chordal error falls from $2.89\times10^{-2}$ to $5.91\times10^{-3}$ as $\Delta t$ decreases from 0.05 to 0.01, consistent with first-order behavior in that tested setting. The separate 3D RKMK4/DOPRI54 test measures approximately second-order convergence; neither result establishes order for all solver paths or inputs.

#### 6.4 Floquet Theory and Linear Stability
The time-dependent variational system $\frac{d\delta\boldsymbol{\theta}}{dt} = \mathbf{J}(t)\delta\boldsymbol{\theta}(t)$ defines a finite-time transition matrix via $\frac{d\boldsymbol{\Phi}}{dt} = \mathbf{J}(t)\boldsymbol{\Phi}(t)$ and $\boldsymbol{\Phi}(0) = \mathbf{I}$. A monodromy matrix is obtained over one period of a periodic orbit; a finite return window on a quasi-periodic trajectory is not automatically Floquet analysis.

The eigenvalues $\mu_k$ of $\mathbf{M}$ define the Floquet multipliers; transverse multipliers within the unit circle are a stability condition under the applicable assumptions. The repository has a walkthrough and test, but no exported numerical Floquet results are cited here. See `QUASI_PERIODIC_FLOQUET_WALKTHROUGH.md` for the derivation and implementation context.

### 7. Conclusion
This repository provides a reproducible benchmark that includes geometric rotor integrators. Current measurements do not show a GA Euler speed or accuracy advantage over RK45; RKMK4 timings and errors vary by configuration, and the 3D RKMK4/DOPRI54 test supports second-order behavior only for its tested case. The rotor representation preserves its norm structurally, while stronger performance, synchronization, hardware, and general convergence claims require additional controlled evidence.
