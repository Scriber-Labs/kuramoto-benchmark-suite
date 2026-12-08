# `impendence.md`

> ### 🔰 Rundown
> > #### 🔖 Impedance in the Kuramoto Benchmark Suite
> 
> > #### 🥅 Goal
> > Begin 🚨 START HERE task list in [TODO.md](@TODO/TODO.md) and update this goal after completing the 
> > task that pertains to this document. 
>
> > #### 📜 "Provenance" Source Trail
> > | 🔱 Source | 📆 Date created | 📆 Date last updated |
> > | :-------- | :-------------- | :------------------- |
> > | 🤖☀️ Dia | 🎄 12-08-2026 | 🎄 12-08-2026 |

---

```md
# Impedance in the Kuramoto Benchmark Suite

The suite is already built on phasors: each oscillator is a unit phasor $e^{i\theta_j}$, and the order parameter

$$
r e^{i\psi} = \frac{1}{N}\sum_{j=1}^{N} e^{i\theta_j}
$$

is just the average of those phasors.

**Caveat:** impedance is a linear, single-frequency concept, and Kuramoto dynamics are nonlinear. Impedance applies in three places: where the coupling comes from physically, how the graph is wired, and how the ensemble responds to a small drive.

---

## 1. Impedance sets the phase lag in the coupling

In physical systems, the coupling comes from a real impedance, which produces **Kuramoto–Sakaguchi** dynamics:

$$
\dot\theta_i = \omega_i + \sum_j K_{ij}\sin(\theta_j - \theta_i - \alpha_{ij})
$$

### Power grids

Each transmission line has an admittance $Y_{ij} = G_{ij} + jB_{ij}$:

- Coupling strength: $K_{ij} \propto |V_i||V_j||Y_{ij}|$
- Phase lag: $\alpha_{ij} = \arctan(G_{ij}/B_{ij})$

A purely reactive (lossless) line has $G = 0$, so $\alpha = 0$, which gives classic Kuramoto. Resistance in the line adds phase lag, and that makes synchronization harder.

### Josephson junction arrays

Wiesenfeld, Colet & Strogatz showed that a series array of Josephson junctions driving a shared RLC load reduces to Kuramoto. The load's complex impedance sets both the coupling strength and its phase.

### Implications for the suite

- A uniform $\alpha$ keeps the global U(1) phase-shift symmetry.
- Any $\alpha \neq 0$ breaks the gradient structure, so there is no conserved energy, and **energy drift is no longer a valid diagnostic**.

---

## 2. The graph Laplacian works like a network of resistors

Treat each edge weight as a conductance. The graph Laplacian $L$ then plays the role of an admittance matrix (Kirchhoff's law in matrix form).

### Effective resistance

The resistance you would measure between nodes $i$ and $j$:

$$
R_{ij}^{\text{eff}} = (e_i - e_j)^\top L^{\dagger} (e_i - e_j)
$$

where $L^\dagger$ is the Moore–Penrose pseudoinverse. Summing over all pairs gives the **Kirchhoff index**, a single number for how well-connected a graph is.

### Sync condition (Dörfler & Bullo)

A network roughly phase-locks when

$$
\|B^\top L^{\dagger}\omega\|_\infty < 1
$$

where $B$ is the incidence matrix and $\omega$ is the vector of natural frequencies. In words: push the frequency mismatch through the "resistor network"; if no edge carries more "current" than the coupling can supply, the network locks.

### Why this is useful

- It predicts synchronization **before integrating anything**.
- Comparing predicted against measured locking is a benchmark in its own right.
- **φ-Shield test:** the coprime adjacency should show up as high effective resistance between the node pairs that would otherwise lock spuriously.

### Sanity checks

- Complete graph $K_N$: $R_{ij}^{\text{eff}} = 2/N$ for all $i \neq j$
- Ring $C_N$: $R_{ij}^{\text{eff}} = \frac{d(N-d)}{N}$ where $d$ is the hop distance

---

## 3. Frequency response of the ZBW ensemble

Drive the ensemble with a small-amplitude signal at frequency $\Omega$ and measure the complex response:

$$
\chi(\Omega) = \frac{\hat{Z}(\Omega)}{\hat{F}(\Omega)}, \qquad Z(t) = r(t)e^{i\psi(t)}
$$

$\chi(\Omega)$ acts like an **admittance of the whole population**. Its magnitude and phase plotted against $\Omega$ make a Bode plot of the ensemble.

### What to expect

- Peaks near the natural-frequency band
- Phase jumps near critical coupling $K_c$
- Larger responses as $K \to K_c$ (critical slowing down)

### Why this is useful

A ground-truth transfer function is a classic first target for system identification. If the dataset is meant for sys-ID benchmarking, $\chi(\Omega)$ is a natural "can you recover this?" test.

### Gotcha

Keep the drive small enough that the response stays linear. Check that doubling the amplitude doubles $|\hat Z|$.

---

## 4. Phasors are already built into the rotor solver

In the Clifford algebra $\operatorname{Cl}_{2,0}$, the bivector satisfies $e_{12}^2 = -1$. That makes the even subalgebra $\{a + b\,e_{12}\}$ a copy of $\mathbb{C}$, so an impedance can be written as

$$
Z = R + e_{12}X
$$

This means the Sakaguchi phase lag can live natively in the GA framework, with no detour through complex numbers.

### Half-angle gotcha

Sandwich-product rotors use half-angles:

$$
R(\theta) = e^{-e_{12}\theta/2}, \qquad v' = R\,v\,\tilde{R}
$$

A rotor encoding phase $\theta$ rotates vectors by $\theta$, but its exponent holds $\theta/2$. When you compare against the RK45 reference, this factor of 2 is easy to get wrong. A regression test will catch it.

---

## References

- Sakaguchi & Kuramoto (1986), *A soluble active rotator model showing phase transitions via mutual entrainment*
- Wiesenfeld, Colet & Strogatz (1996), *Synchronization transitions in a disordered Josephson series array*
- Dörfler, Chertkov & Bullo (2013), *Synchronization in complex oscillator networks and smart grids*, PNAS
- Dörfler & Bullo (2014), *Synchronization in complex networks of phase oscillators: A survey*, Automatica


```
