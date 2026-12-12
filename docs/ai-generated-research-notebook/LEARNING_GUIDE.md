# 📘 Kuramoto Research & Learning Guide
*A Portfolio of Geometric Mechanics, Synchronization, and Quantum Bridges*

> ⚠️ **AI-GENERATED CONTENT NOTICE:** This learning guide was drafted with the assistance of an AI (Junie). It is intended as an educational resource and theoretical overview of the `kuramoto-benchmark-suite`.

## Overview
This guide serves as the theoretical backbone of the `kuramoto-benchmark-suite`. It bridges first-principles physics (Fluid Dynamics, Lie Algebras) with modern computational tools (Geometric Algebra, Quantum Circuits).

---

## 1. The Mathematical Foundation: Geometric Algebra (GA)
### 1.1 Why Rotors?
In standard Kuramoto models, the state is an angle $\theta$. In higher dimensions (Lohe model), it's a unit vector $\vec{u}$. Rotors $R$ generalize both by representing rotations as elements of a Clifford Algebra:
$$R = \exp(-B \theta / 2)$$
where $B$ is a unit bivector defining the plane of rotation.

### 1.2 Bivector Torque Derivation
The interaction between oscillators $i$ and $j$ can be viewed as a "pull" in the plane formed by their orientation vectors $v_i$ and $v_j$. 
In GA, this plane is the **outer product** (wedge product):
$$\text{Torque}_{ij} = v_j \wedge v_i$$
When $N$ is large, we interact with the **Mean Field**:
$$v_{\text{mean}} = \frac{1}{N} \sum_j v_j$$
The bivector torque is $T_i = K(v_{\text{mean}} \wedge v_i)$. With the repository's rotor convention, the full generator is $\Omega_i = \omega_i e_{12} - T_i$; the minus sign gives the attractive Kuramoto phase interaction. The rotor evolves as:
$$\frac{dR_i}{dt} = -\frac{1}{2} \Omega_i R_i$$

### 1.3 Discrete Rotor Composition & Operational Accessibility
When compiling discrete rotation steps or analyzing sub-Nyquist coprime sampling strides, continuous dynamics reduce to compositions of discrete generator rotors:
$$R_m = \exp\left(-\frac{B\pi}{m}\right), \qquad R_n = \exp\left(-\frac{B\pi}{n}\right) \quad (\gcd(m, n) = 1)$$
To synthesize a finer target rotation $R\left(\frac{2\pi}{mn}\right)$ via sequential applications $R_m^x R_n^y$, matching the exponent requires:
$$\frac{x}{m} + \frac{y}{n} = \frac{1}{mn} \implies nx + my = 1$$

#### The Positivity Constraint & Operational Accessibility
While Bézout's identity guarantees unrestricted integer solutions $(x, y) \in \mathbb{Z}^2$, for any $m, n > 1$ the inequality $nx + my \ge n + m > 1$ ensures that **no strictly positive solutions ($x, y > 0$) exist**. Standard Bézout solutions necessarily require negative integer powers (inverse rotations $R^{-1}$).

In physical systems—such as quantum phase gate synthesis without inverse gate overhead, forward-only numerical ODE stepping, or non-reversible physical actuators—inverse operations may not be operationally accessible.

#### Resolution via Modular Periodic Winding
Because spatial vector rotations satisfy $R(\theta + 2\pi) = R(\theta)$, adding an integer number of full periods $k \ge 1$ preserves the exact target orientation:
$$\frac{x}{m} + \frac{y}{n} = \frac{1}{mn} + k \implies nx + my = 1 + kmn$$
For example, with coprime generators $m=7, n=11$ and $k=1$:
$$11x + 7y = 78 \implies x = 2, \quad y = 8 \implies R\left(\frac{2\pi}{77}\right) = R_7^2 R_{11}^8$$
This distinguishes **mathematical reversibility** (unrestricted integer linear combinations) from **operational accessibility** (strictly forward-only transformations under modular equivalence), demonstrating how periodic manifold topology enables forward-only synthesis of fine geometric rotations.

---

## 2. The Fluid Flow Analogy (Vorticity)
### 2.1 Bivector as Vorticity
In fluid mechanics, **vorticity** $\zeta$ is a bivector representing local angular velocity. 
A synchronization transition in the Kuramoto model is mathematically equivalent to the formation of a **vortex** in phase space.
- **Laminar Flow**: Oscillators move independently (incoherence).
- **Vortex Core**: Oscillators cluster and rotate together (synchronization).

### 2.2 Visualizing the Pull
By mapping the bivector torque $\Omega(x,y)$ to a vector field, we can use **streamplots** to visualize how the "fluid of oscillators" flows toward the synchronized state. The streamlines represent the paths of least resistance on the manifold.

---

## 3. The Quantum Bridge: SCF Mapping
### 3.1 Self-Consistent Field (SCF)
Direct pairwise evaluation of the non-linear interaction costs $O(N^2)$ classical work. The **SCF approximation** treats each oscillator as moving in a time-dependent mean field $v_{\text{mean}}(t)$; the `vectorized_geometric` complete-graph path computes that field in $O(N)$ classical work. This does not make the mean-field calculation free or establish end-to-end quantum complexity.

### 3.2 Idealized Parallel Gate Layer
If $v_{\text{mean}}(t)$ has already been computed classically, the update for all $N$ oscillators can be represented in parallel using single-qubit rotation gates $R_z(\phi_i)$:
$$\phi_i = (\omega_i + K R \sin(\psi - \theta_i)) \Delta t$$
In an idealized gate-depth count, these independent gates form one layer with width $N$. The classical mean-field calculation itself requires work (and data access) that grows with $N$; circuit generation alone does not demonstrate constant-depth end-to-end simulation or execution on quantum hardware.

---

## 4. High-Order Lie-Group Integrators & Cartesian Product Manifolds
### 4.1 Runge-Kutta Munthe-Kaas (RKMK4) on Lie Algebras
On $S^1$, integrating the unconstrained angle $\theta$ directly is ordinary Runge-Kutta; there is no unit-norm invariant for an angle-space solver to violate. On $S^2$, an unprojected Euclidean RK45 vector trajectory can drift off the unit sphere; `test_euclidean_rk45_vector_trajectory_can_drift_off_s2` demonstrates this for a constant-rotation example, not a coupled Kuramoto accuracy comparison.
Runge-Kutta Munthe-Kaas (RKMK) maps stages into the **Lie algebra** $\mathfrak{g} \cong \bigwedge^2 \mathbb{R}^n$ and advances the group state via exponentials. The familiar weighted-stage update is a fourth-order method in the commutative 2D phase case:
$$y_{n+1} = y_n \exp\left(-\frac{\Delta t}{2} \left[\frac{\omega_1 + 2\omega_2 + 2\omega_3 + \omega_4}{6}\right] B\right)$$
The implementation preserves rotor norm by composing exponentials, but noncommuting 3D stages require inverse-dexp corrections for the nominal higher orders. A DOP853 comparison in `tests/test_ga_rotor_invariants.py` measures approximately second-order convergence for both RKMK4 and DOPRI54 on one seeded $S^2$ case; this is not a universal bound. Existing norm assertions use tolerances of $10^{-12}$ and $10^{-14}$, which are test thresholds rather than accuracy measurements.

### 4.2 Dormand-Prince 5(4) (DOPRI54) with FSAL Caching
The implementation includes an embedded pair and adaptive error control. Its 3D convergence test measures second order for the case above; do not infer fifth-order accuracy on $S^2$ without the missing noncommutative corrections.
1. **Embedded Pair**: 7 Lie-algebra stages evaluate both a 5th-order candidate $y_5$ and a 4th-order candidate $y_4$, estimating local truncation error directly on the bivector space:
   $$\text{LTE} = \Delta t \left\| \sum_{i=1}^7 (b_i^{(5)} - b_i^{(4)}) \omega_i \right\|_\infty$$
2. **First-Same-As-Last (FSAL)**: The 7th velocity stage evaluated at the accepted state $y_5$ satisfies $\omega_7 = \Omega(y_5, K)$, which is identical to stage 1 $\omega_1$ of the next step. Reusing this cached bivector reduces the cost from 7 evaluations to 6 per accepted step.
3. **Cartesian Product $\operatorname{Spin}(n)^N$**: The total network manifold is the direct product group $\mathcal{M} = \operatorname{Spin}(n)^N$. The group exponential factorizes cleanly across all $N$ oscillators, allowing vectorized SIMD evaluation while tracking component-wise maximum error across the ensemble.

### 4.3 Time-Reversal Symmetry & Symplectic Properties
In conservative systems ($K=0$ or symmetric potential gradients), the continuous dynamics are time-reversible ($t \to -t, \omega \to -\omega$). Numerical round trips still have discretization error. The DOPRI54 test checks a one-second forward integration followed by a one-second reverse integration and requires the chordal phase discrepancy to be below $10^{-12}$. A separate 50-second RKMK4 test checks finite output and shape only; it does not establish a 50-second round-trip error bound.

---

## 5. Numerical Analysis for Nonlinear Systems
### 5.1 Stability
Numerical stability and temporal resolution are distinct. With angular frequencies in radians per unit time, the solver estimates $r_{\max}=\max_i\|\omega_i\|+|K|\max_i\sum_j|A_{ij}|/N$ (using the scalar absolute value in 2D) and applies $\Delta t\le\min(\pi/r_{\max},\delta\theta/r_{\max})$, where $\delta\theta$ is `max_phase_increment`. At the default $\delta\theta=1$ rad, the phase-increment cap $1/r_{\max}$ is stricter than $\pi/r_{\max}$ and is active; a $0.5$ rad threshold would only follow from the old, dimensionally inconsistent bound. The rigorous benchmark explicitly disables this automatic substepping. These are resolution rules, not a proof of explicit-Euler stability or accuracy.

### 5.2 Consistency
A method is **consistent** if the local truncation error goes to zero as $\Delta t \to 0$. Geometric Euler is first-order in time and exponential rotor updates preserve unit norm. The 2D RKMK4 path is fourth-order for its commutative phase dynamics; the tested 3D RKMK4 and DOPRI54 paths are approximately second-order on the documented case. DOPRI54's fifth-order label does not establish fifth-order convergence on $S^2$.

### 5.3 Convergence (Lax Equivalence Theorem)
For linear problems, the Lax Equivalence Theorem states that **Consistency + Stability = Convergence**. For nonlinear systems like Kuramoto, convergence requires suitable stability and regularity conditions. In the checked-in sweep, GA Euler's error decreases from $2.71\times10^{-2}$ to $5.56\times10^{-3}$ at $N=50$ as $\Delta t$ changes from $0.05$ to $0.01$, consistent with first-order convergence for that tested case against a DOP853 numerical reference. DOP853 is not an exact physical ground truth, and this result does not establish convergence for every GA solver.

---

## 6. Key Sources & Citations
- **Kuramoto (1975)**: "Self-entrainment of a population of coupled non-linear oscillators."
- **Munthe-Kaas (1998)**: "Runge-Kutta methods on Lie groups."
- **Dormand & Prince (1980)**: "A family of embedded Runge-Kutta formulae."
- **Lohe (2009)**: "Non-abelian Kuramoto models and synchronization."
- **Doran & Lasenby (2003)**: "Geometric Algebra for Physicists." (Standard GA reference).
- **Acebrón et al. (2005)**: "The Kuramoto model: A simple paradigm for synchronization phenomena."

---

## 7. Glossary of Geometric Mechanics
- **Bivector ($\Omega$ / $B$):** An oriented area element. In 2D, it represents the plane of rotation. Mathematically, it is the outer product of two vectors.
- **Rotor ($R$):** An operator that performs a rotation via the "sandwich product" $v' = R v \tilde{R}$. It generalizes complex numbers and quaternions.
- **Wedge Product ($\wedge$):** The operation that creates a bivector from two vectors. It captures the "directed area" between them.
- **Lie Algebra ($\mathfrak{spin}(n)$):** The tangent space at the identity of the rotor group, isomorphic to the space of 2-blades (bivectors) $\bigwedge^2 \mathbb{R}^n$.
- **FSAL (First-Same-As-Last):** An optimization in embedded Runge-Kutta methods where the final stage of an accepted step is reused as the initial stage of the next step.
- **Order Parameter ($R$):** A measure of how synchronized a system is ($R=0$ for random, $R=1$ for perfect alignment).
- **Manifold:** The space where the oscillators live. For Kuramoto, this is the $S^1$ circle. For Lohe, it is the $S^2$ sphere.
- **Hamiltonian ($H$):** A scalar function representing the total energy of a system. Synchronization transitions are often viewed as "energy minimizing" trajectories.

---

## 8. Dash App Bridge Protocol
The `kuramoto-dash-app` can ingest pre-computed simulation data from this suite. Two export options are available:

### 8.1 Legacy Export (scripts/export_to_dash.py)
The `scripts/export_to_dash.py` script converts `.npz` files to JSON with basic fields.
- **Data Format**: `JSON` (orient='split') containing metadata and a structured data frame.
- **Fields**: `time`, `node_i` (phases), `order_parameter`.

### 8.2 Enhanced Export (kuramoto dash-export)
The `kuramoto dash-export` CLI subcommand runs a simulation and exports enriched JSON in one step:

```bash
kuramoto dash-export -n 50 -k 1.5 -t 200 --topology small_world -o data/dash_export.json
```

**Enhanced JSON Schema:**

```json
{
  "metadata": {
    "n_oscillators": 50,
    "timesteps": 200,
    "coupling": 1.5,
    "noise_std": 0.0,
    "solver": "rk45",
    "dt": 0.05,
    "topology_type": "small_world",
    "topology_stats": {
      "num_nodes": 50,
      "num_edges": 100,
      "density": 0.082,
      "avg_degree": 4.0
    },
    "solver_params": {
      "dt": 0.05,
      "noise_std": 0.0,
      "locking_threshold": 0.1,
      "locking_window": 10
    }
  },
  "data": {
    "columns": ["time", "node_0", ..., "node_49", "order_parameter", "mean_field_phase", "locking_fraction"],
    "data": [[...], ...]
  }
}
```

**New Fields:**
- **`mean_field_phase`** (ψ(t)): The collective phase angle of the oscillator population, computed as `arg(mean(exp(i·θ)))`. Complements R(t) by showing the direction of synchronization.
- **`locking_fraction`**: The fraction of oscillators whose instantaneous frequency is locked to the mean frequency (within a threshold over a sliding window). Values range from 0 (no locking) to 1 (all oscillators phase-locked).
- **`topology_stats`**: Network graph metrics (node count, edge count, density, average degree) derived from the adjacency matrix.
- **`solver_params`**: Simulation parameters (dt, noise, locking detection thresholds) for reproducibility.

**Loading in Dash:**
```python
import json
import pandas as pd

with open("data/dash_export.json") as f:
    exported = json.load(f)

metadata = exported["metadata"]
df = pd.DataFrame(exported["data"]["data"], columns=exported["data"]["columns"])
```

The `data` field uses `orient='split'` for backward compatibility with the existing Dash app.

---
*Created by Eigenscribe & Junie*
