# Kuramoto Benchmark Suite (v2.1) — Architecture & Integration Schemes Specification

## 1. System Overview & Architecture Diagram

The `kuramoto-benchmark-suite` (v2.1) has evolved from a single classic RK45 integrator into a multi-paradigm simulation, benchmark, and quantum emulation suite for coupled oscillator systems across Riemannian manifolds, Clifford Geometric Algebra multivector spaces, and quantum Hilbert spaces.

```mermaid
---
config:
  theme: base
  look: classic
  themeVariables:
    background: "#0D1117"
    primaryColor: "#14B5FF"
    primaryTextColor: "#F0F6FC"
    primaryBorderColor: "#14B5FF"
    lineColor: "#14B5FF"
    secondaryColor: "#0070EB"
    tertiaryColor: "#0D1117"
    fontFamily: "'Aclonica', sans-serif"
    fontSize: "15px"
    clusterBkg: "rgba(255, 255, 255, 0.03)"
    clusterBorder: "#30363D"
    edgeLabelBackground: "#0D1117"
    nodeSpacing: 45
    rankSpacing: 75
    borderRadius: "10"
  flowchart:
    curve: basis
    useMaxWidth: true
    htmlLabels: true
  themeCSS: |
    .node rect, .node circle, .node ellipse, .node polygon, .node path { fill-opacity: 0.9; stroke-width: 2px; }
    .cluster rect { rx: 16; ry: 16; }
    .nodeLabel, .edgeLabel, .cluster-label, .cluster-label text, .label, .label text, text, .katex, .katex *, .MathJax, .MathJax *, mjx-container, mjx-container * { color: #F0F6FC !important; fill: #F0F6FC !important; -webkit-text-fill-color: #F0F6FC !important; }
---
flowchart TD

subgraph Client_API["1️⃣ Client & High-Level API Layer"]
    CLI["kuramoto CLI Suite<br/>(generate, time, network, psd, fourier, qasm)"]
    Notebooks["Interactive Notebooks & Benchmarks<br/>(failure_modes, sanity_checks, quantum_sanity_checks)"]
    API_Gen["generate_kuramoto_dataset()<br/>Unified Functional API"]
    Direct_Solvers["Direct Solver Interfaces<br/>KuramotoModel / RotorSolver / QuantumRotorSolver"]
end

subgraph Model_Orchestration["2️⃣ Model Orchestration & Configuration Layer"]
    Config["SimulationConfig & Solver Types<br/>(N, K, topology, dt, seed, initial_phases, solver_type)"]
    Topology["Network Topologies (load_topology)<br/>Ring, Erdos-Renyi, Small-World, Tree-of-Life, Bipartite, Complete"]
    Temporal_Ctrl["Temporal Resolution Controller<br/>- Nyquist Criterion: dt &le; 1 / (2 &times; max_rate)<br/>- Max Phase Increment Guard: dt &le; max_&Delta;&theta; / max_rate<br/>- Adaptive Error Controller: LTE &le; tol"]
end

subgraph Physics_Law["3️⃣ Dynamical Physics & Algebra Generators"]
    Phase_Physics["Phase-Space Vector Field (R<sup>N</sup>)<br/>d&theta;<sub>i</sub>/dt = &omega;<sub>i</sub> + (K/N) &sum; A<sub>ij</sub> sin(&theta;<sub>j</sub> - &theta;<sub>i</sub>)"]
    GA_2D_Physics["2D Clifford Bivector Torque (Cl<sub>2,0</sub>)<br/>&Omega;<sub>i</sub> = &omega;<sub>i</sub> e<sub>12</sub> - K (v<sub>mean,i</sub> &and; v<sub>i</sub>)<br/>dR<sub>i</sub>/dt = -1/2 &Omega;<sub>i</sub> R<sub>i</sub>"]
    GA_3D_Physics["3D Spin(3) Lohe Matrix/Bivector Torque (Cl<sub>3,0</sub>)<br/>&Omega;<sub>i</sub> = &Omega;<sub>nat,i</sub> - K (v<sub>mean,i</sub> &and; v<sub>i</sub>)"]
    Quantum_Physics["Quantum SCF Collective Hamiltonian<br/>H(t) = -1/2 &sum;<sub>j</sub> &Omega;<sub>j</sub>(t) &sigma;<sub>j</sub><sup>z</sup><br/>Unitary Evolution: U(dt) = &bigotimes;<sub>j</sub> R<sub>Z</sub>(&Omega;<sub>j</sub> dt)"]
end

subgraph State_Representations["4️⃣ Multi-Manifold State Representations"]
    PhaseState["Phase Vector: &theta; &isin; R<sup>N</sup><br/>Canonical phase angles"]
    RotorArray["Contiguous Rotor Array Buffer (_rotor_array)<br/>- 2D Cl(2): [scalar, e12] components<br/>- 3D Cl(3): [scalar, e12, e13, e23] components<br/>Fast SIMD/NumPy Vectorized State"]
    RotorState["Clifford Rotor Objects (R<sub>i</sub> &isin; Spin(n))<br/>Multivector Objects: R<sub>i</sub> = exp(-B &theta;<sub>i</sub> / 2)"]
    QuantumState["Quantum N-Qubit Statevector<br/>|&psi;&rang; = &bigotimes;<sub>j</sub> (cos(&theta;<sub>j</sub>/2)|0&rang; + sin(&theta;<sub>j</sub>/2)|1&rang;)"]
    Sync["Bidirectional Manifold Synchronizer<br/>_sync_array_from_rotors() &harr; _sync_rotors_from_array()"]
end

subgraph Integrator_Ecosystem["5️⃣ Comprehensive Numerical Integration Schemes"]
    subgraph Classic_Scheme["A. Classical Phase-Space Integrator"]
        RK45_Int["Adaptive RK45 (solve_kuramoto)<br/>SciPy Dormand-Prince 5(4) with continuous interpolant"]
    end

    subgraph Explicit_GA_Schemes["B. First-Order & Mean-Field Rotor Integrators"]
        Vec_Euler["Vectorized GA Euler (step_euler_vectorized_geometric)<br/>Pure NumPy bivector torque step on rotor buffer"]
        Geom_Euler["Clifford Multivector Euler (step_euler_geometric)<br/>Direct object-level GA rotor update"]
        Fast_Euler["Fast Mean-Field Euler (step_euler_fast)<br/>O(N) all-to-all complex order parameter acceleration"]
        Std_Euler["Standard Pairwise Euler (step_euler)<br/>Phase-space difference stepping"]
    end

    subgraph Higher_Order_GA_Schemes["C. Geometric & Lie-Group Integrators"]
        Midpoint_Geom["Geometric Midpoint-Style Update (step_midpoint_geometric)<br/>3D convergence order requires validation"]
        Pred_Corr["Embedded Predictor-Corrector (step_predictor_corrector)<br/>Heun/Midpoint embedded stages with LTE estimation"]
        Lie_RKMK4["RKMK-Style Rotor Update (step_rkmk4)<br/>4th order in 2D; tested 3D case is 2nd order"]
        DOPRI54_Geom["Embedded Dormand-Prince Tableau (step_adaptive_dopri54)<br/>3D tested case is 2nd order; FSAL & adaptive control"]
        Adaptive_Emb["Adaptive Embedded Stepper (step_adaptive_embedded)<br/>Automatic dt adjustment with LTE error tolerances"]
    end

    subgraph Quantum_SCF_Schemes["D. Quantum Self-Consistent Field (SCF) Solvers"]
        Q_Statevector["Quantum Statevector Mode (statevector)<br/>Deterministic update for a classical SCF field"]
        Q_Expectation["Quantum Expectation Mode (expectation)<br/>Analytical Pauli X, Y, Z observable evaluation"]
        Q_ShotSampling["Quantum Shot Sampling Mode (shot_sampling)<br/>Synthetic projective sampling; no hardware result"]
        QASM_Gen["OpenQASM 2.0 Exporter (to_qasm)<br/>Generated circuit; hardware execution not established"]
    end

    subgraph SubNyquist_Schemes["E. Dual-Channel Coprime Sub-Nyquist Sampling"]
        Coprime_Sampler["CoprimeSamplerWrapper (Dual-rate decimation)<br/>Channels M (stride M) & N (stride N), gcd(M,N)=1"]
        CRT_Recon["CRT Frequency Reconstruction<br/>Channel M -> k_n = k mod N; Channel N -> k_m = k mod M<br/>f_k = k / (MN T_S), k = 0,...,MN-1"]
    end
end

subgraph Diagnostics_Layer["6️⃣ Observables, Symmetries & Diagnostics Layer"]
    Obs_Phase["Phase Extraction & Unwrapping Engine<br/>extract_phases(): &theta;<sub>i</sub> = 2 atan2(-b, a) mod 2&pi;"]
    Obs_OP["Order Parameter Engine<br/>- Complex order parameter: r(t) = &lang;exp(i&theta;)&rang;<br/>- Vector order parameter: &lang;v<sub>i</sub>&rang; on S<sup>dim-1</sup><br/>- Synchronization strength: ||r|| or ||&lang;v&rang;||"]
    Obs_Lie["Symmetry & Diagnostics Tracker<br/>- U(1) Phase-Shift Invariance<br/>- Energy and Contraction Metrics<br/>- Forward-Backward Round-Trip Residual"]
    Obs_Spectral["Spectral Analytics Engine<br/>- Fourier amplitude spectrum & convergence<br/>- Power Spectral Density (PSD) variability<br/>- Spectral drift detection"]
    Dataset_Out["KuramotoDataset (Immutable Output Container)<br/>Serialization (.npz, .h5, JSON analytics)"]
end

%% Client & Routing
Client_API --> Config
Client_API --> Direct_Solvers
Config --> Model_Orchestration
Topology --> Physics_Law
Temporal_Ctrl --> Integrator_Ecosystem

%% Model to State & Physics
Model_Orchestration -->|"Initializes state"| State_Representations
RotorState <--> Sync
Sync <--> RotorArray

%% Physics to Integrator Mapping
Phase_Physics --> Classic_Scheme
GA_2D_Physics --> Explicit_GA_Schemes
GA_2D_Physics --> Higher_Order_GA_Schemes
GA_3D_Physics --> Higher_Order_GA_Schemes
Quantum_Physics --> Quantum_SCF_Schemes

%% State to Integrator Mapping
PhaseState --> RK45_Int
PhaseState --> Std_Euler
PhaseState --> Fast_Euler
RotorArray --> Vec_Euler
RotorArray --> Midpoint_Geom
RotorArray --> Pred_Corr
RotorArray --> Lie_RKMK4
RotorArray --> DOPRI54_Geom
RotorArray --> Adaptive_Emb
RotorArray --> Coprime_Sampler
RotorState --> Geom_Euler
QuantumState --> Q_Statevector
QuantumState --> Q_Expectation
QuantumState --> Q_ShotSampling
QuantumState --> QASM_Gen

%% Integrator state updates & sampling
Integrator_Ecosystem -->|"Advances state along manifold"| State_Representations
Coprime_Sampler --> CRT_Recon

%% State to Diagnostics
State_Representations --> Diagnostics_Layer
RotorArray --> Obs_Phase
RotorState --> Obs_OP
PhaseState --> Obs_OP
QuantumState --> Obs_Phase
QuantumState --> Obs_OP
CRT_Recon --> Obs_Spectral
Diagnostics_Layer --> Obs_Lie
Diagnostics_Layer --> Obs_Spectral
Diagnostics_Layer --> Dataset_Out
```

---

## 2. Taxonomy of Numerical Integration Schemes

The suite organizes numerical integrators into four distinct operational paradigms:

### Paradigm A: Classical Phase-Space Integrator (`rk45`)
- **Module**: `kuramoto.solvers.rk45` (`solve_kuramoto`)
- **Manifold**: Flat Phase Space $\theta \in \mathbb{R}^N$
- **RHS Formulation**:
  $$\frac{d\theta_i}{dt} = \omega_i + \frac{K}{N}\sum_{j=1}^N A_{ij}\sin(\theta_j - \theta_i)$$
- **Stepping Mechanism**: Adaptive Runge-Kutta Dormand-Prince 5(4) via `scipy.integrate.solve_ivp`.
- **Characteristics**: Adaptive angle-space integration for phase-only dynamics. An unwrapped phase has no unit-norm invariant to preserve; a separate Euclidean vector embedding on $S^2$ can drift from unit norm, as shown by the constant-rotation RK45 test.

---

### Paradigm B: Explicit & Mean-Field GA Rotor Solvers
- **Module**: `kuramoto.solvers.rotor` (`RotorSolver`)
- **Manifold**: Spin Group $\operatorname{Spin}(2) \cong U(1)$ or $\operatorname{Spin}(3) \cong SU(2)$
- **Bivector Generator**: $\Omega_i = \omega_i e_{12} - K (v_{\text{mean},i} \wedge v_i)$, $\dot{R}_i = -\frac{1}{2}\Omega_i R_i$
- **Schemes**:
  1. `vectorized_geometric` (`rotor`): Vectorized fixed-step Euler update on contiguous `_rotor_array` buffers $[a_i, b_i]$; the exponential rotor update preserves unit norm algebraically, while runtime depends on the full solver path.
  2. `euler_geometric` (`geometric`): Object-level multivector Clifford algebra stepping with geometric wedge products.
  3. `euler_fast` (`fast`): Mean-field acceleration computing the complex order parameter $r = \frac{1}{N}\sum_j e^{i\theta_j}$ in $O(N)$ operations for dense/all-to-all topologies instead of $O(N^2)$ pairwise loops.
  4. `euler_standard` (`standard`): Standard phase-space Euler stepping.

---

### Paradigm C: Geometric, Higher-Order & Adaptive Lie-Group Integrators
- **Module**: `kuramoto.solvers.rotor` (`RotorSolver`)
- **Manifold**: Rotor exponentials preserve unit norm algebraically; finite-precision error and trajectory accuracy remain separate measurements.
- **Schemes**:
  1. `midpoint_geometric` (`midpoint`): Geometric midpoint-style update with an exponential rotor step; its convergence order on noncommuting 3D dynamics is not established by the current tests.
  2. `predictor_corrector` (`pc`): Embedded Euler-Heun predictor/corrector with a local error estimate; its 3D convergence order is not yet measured.
  3. `rkmk4` (`geometric_rk4`): Four-stage Lie-group rotor update. It reduces to classical fourth-order RK in the commutative 2D phase case; the implementation omits inverse-dexp corrections for 3D stages, where the seeded DOP853 test measures approximately second-order convergence for one case.
  4. `adaptive_dopri54` (`dopri54`): Seven-stage embedded Dormand-Prince tableau with First-Same-As-Last (FSAL) caching and adaptive step control. Its 3D fixed-step test measures approximately second-order convergence for one case; fifth-order accuracy is not established for noncommuting dynamics.
  5. `adaptive_embedded` (`adaptive`): Embedded adaptive time stepper with configurable `adaptive_rtol`, `adaptive_atol`, `dt_min`, and `dt_max`.

---

### Paradigm D: Quantum Self-Consistent Field (SCF) Solvers
- **Module**: `kuramoto.solvers.quantum_rotor` (`QuantumRotorSolver`, `step_quantum_scf`)
- **State Space**: $N$-qubit Hilbert space $(\mathbb{C}^2)^{\otimes N}$, $|\psi\rangle = \bigotimes_{j=1}^N \left(\cos\frac{\theta_j}{2}|0\rangle + \sin\frac{\theta_j}{2}|1\rangle\right)$
- **Mean-Field Generator**:
  $$\Omega_j(t) = \omega_j + \frac{K}{N}\sum_k A_{jk}\sin(\theta_k - \theta_j)$$
  $$H(t) = -\frac{1}{2}\sum_{j=1}^N \Omega_j(t)\sigma_j^z, \quad U(\Delta t) = \bigotimes_{j=1}^N R_Z(\Omega_j \Delta t)$$
- **Execution Modes**:
  1. `statevector`: Deterministic statevector propagation for the assumed classically computed SCF field; this is not an end-to-end coupled-system or hardware result.
  2. `expectation`: Analytical Pauli observable extraction $\langle \sigma^x \rangle = \sin\theta_j$, $\langle \sigma^z \rangle = \cos\theta_j$.
  3. `shot_sampling`: Synthetic projective sampling with a configurable shot count; it is not a hardware noise model or QPU measurement.
  4. `to_qasm()`: OpenQASM 2.0 circuit serialization; no hardware execution is established by circuit generation.

---

### Paradigm E: Dual-Channel Coprime Sub-Nyquist Sampling
- **Module**: `kuramoto.solvers.coprime` (`CoprimeSamplerWrapper`, `CoprimeSampleResult`)
- **Sampling Scheme**: Dual sub-Nyquist channels named by stride, with coprime $M,N$ ($\gcd(M,N)=1$); Channel M observes $k_n=k\bmod N$, and Channel N observes $k_m=k\bmod M$.
- **Fine-Grid Frequencies**: For coherent tones, $f_k = k/(MN T_S)$, $k=0,\ldots,MN-1$, where $T_S$ is the base integration timestep. Stride $S$ observes $k\bmod(MN/S)$.
- **Frequency Reconstruction**: The Chinese Remainder Theorem (CRT) and Bézout coefficients $a,b$ with $aM+bN=1$ give $k=(k_m bN+k_n aM)\bmod(MN)$ via `coprime_reconstruct_frequency`.
- **Diagnostics**: Spectral drift detection (`detect_spectral_drift`) and phase correlation monitoring.

---

## 3. Observables, Invariants & Diagnostics Architecture

The diagnostics pipeline (`kuramoto.metrics.analytics_engine`, `kuramoto.order_parameter`, `kuramoto.analysis.spectral`) extracts structural physics metrics across all integration schemes:
- **Order Parameters**: $r(t) = \left|\frac{1}{N}\sum_j e^{i\theta_j}\right|$, vector order parameter $\langle v \rangle \in S^{n-1}$, and coupling susceptibility $\chi = N(\langle r^2 \rangle - \langle r \rangle^2)$.
- **Lie Symmetry Invariance**: Tracks global phase-shift invariance; no Noether-current conservation claim is made without a model-specific derivation and metric.
- **Round-Trip Reversibility**: Time-reversal residual test comparing forward-backward step recovery ($\Delta t \to -\Delta t$); it is not a symplecticity test.
- **Spectral PSD & Fourier Analysis**: FFT amplitude spectra, power spectral density (Welch method), and peak frequency convergence.

---

## 4. API & Integration Contract for Dashboard (Dash / Plotly)

All solvers conform to the unified signature:
```python
dataset = generate_kuramoto_dataset(
    n_oscillators=N,
    coupling=K,
    topology="ring" | "erdos_renyi" | "small_world" | "tree_of_life" | "complete",
    solver_type="rk45" | "vectorized_geometric" | "rkmk4" | "dopri54" | "midpoint" | "quantum_statevector" | "shot_sampling",
    timesteps=1000,
    dt=0.01,
    seed=42,
)
```
Outputs standard immutable `KuramotoDataset` with `.theta`, `.dtheta`, `.time`, `.omega`, and `.order_parameter`.
