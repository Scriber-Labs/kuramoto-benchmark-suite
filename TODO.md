# ✅ TODO.md

- [x] Add a dim-3 predictor-corrector regression test for bivector method-name drift (`tests/test_ga_rotor_invariants.py::test_step_predictor_corrector_dim3_is_finite`).
- [ ] 🚨 START HERE
  - [ ] Investigate the item(s)/deliverable(s) pertaining to the last task
  - [ ] Impendence & Phasor Extensions
    - [ ] 0️⃣  Preliminaries
      - [ ] Check whether a phase-lag parameter already exists in `config.py` or `solvers/`
      - [ ] If it does exist, update any references to the phase-lag parameter to ``alpha``
    - [ ] 1️⃣  (Graph) Analysis: Effective resistance of a network
      - [ ] Graph analysis preliminary tasks
        - [ ] Locate your graph-theory analysis functions
        - [ ] Decide whether to relocate them.
        - [ ] Relocate them if you decide to.
        - [ ] Check to see whether a function(s) for computing the graph Laplacian and other graph-Laplacian related
          measures already exists.
          - [ ] Create function(s) for computing the graph Laplacian if it already doesn't exist 
          - [ ] Create other graph Laplacian-related functions wherever graph Laplacian is defined in `src/`
            - [ ] Create definition/function `compute_laplacian_pseudoinverse() ->  L*` that computes the Laplacian pseudoinverse `L*` (dense for small N; consider sparse solve for large N)
          - [ ] Create a script named `effective_resistance.py` in official graph-theory analysis directory.
          - [ ] Consider if I want to design as a class object
          - [ ] Type up starter imports and type aliases
            - [ ] Imports
              - [ ] Graph Laplacian-based function(s)
                - [ ] Graph Laplacian pseudoinverse
                - [ ] tbd
              - [ ] 🎭 Type aliases (❓)
                - [ ] `L* = compute_laplacian_pseudoinverse()`
                - [ ] tbd
          - [ ] Add the functions for the following computations:
            - [ ] pairwise effective resistance `R_ij = (e_i - e_j)^T L* (e_i - e_j)`
            - [ ] Kirchoff index (sum of all `R_ij`) as a scalar per-topology summary
          - [ ] Decide when to take short digression to starting a provenance source for assigning scriber-core 
            `COLOR_PALLETE` colors to physical units
          - [ ] Figure out when/how I want to implement in effective resistance-related cli/visualizations
          - [ ] Create function for the Dorfler-Bullo sync test: `||B^T L* omega||_infty < 1`
          - [ ] Run smoke tests in the benchmark suite (e.g., ring, small-world, 🌳EH, bipartite, Erdos-Renyi, 
            complete, etc. )
            - [ ] 🎭 Establish example circuit (one example per toplogy)
            - [ ] Pure topolgy analysis
              - [ ] pairwise effective resistance
              - [ ] Kirchoff index
            - [ ] Dorfler-Bullo sync test
      - [ ] Create `../notebooks/benchmarks/`and add `effective_resistance_analysis.ipynb`
      - [ ] Unit tests: complete graph and ring have known closed-form `R_eff`
        - [ ] Figure out what network topology conditions govern whether a closed form `R_eff` exists
        - [ ] Results rundown
      - [ ] Benchmark predicted lock vs. measured lock for each topology in benchmark suite (from `r(t)` steady state 
        of valid networks - i.e., parameters give result in synchronized states over long horizon)
        - [ ] Print hypothesis-based rundown of results: 1 outcome 'grid' per topology (provenance source is the 
          research methods in neuroscience textbook with the truth table-like 'figure/image' that identifies type 1 and 2 
          errors outcomes) per topolgy
          - [ ] Review false positive and negatives and map to type 1 and 2 errors
          - [ ] Decide how you want to visualize results
      - [ ] φ-Shield check: confirm coprime adjacency shows high `R_eff` between pairs that would otherwise lock spuriously
      - [ ] Add effective-resistance plots/heatmaps to the visualization module
        - [ ] Get a grip on visualizations functionality
        - [ ] Decide on color scheme(s) for plots/heatmaps (make sure you use provenance source(s) you create(d) for 
          anything with physical units!)
    - [ ] 2️⃣ Type Dia-generated markdown notes on Impendence in `kuramoto-benchmark-suite`
          ```md
          # 🤖☀️ Impedance in the Kuramoto Benchmark Suite
    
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

    - [ ] 3️⃣ Impedance in the GA rotor solver
      - [ ] Represent impedance in the even subalgebra of Cl(2,0): `Z = R + e₁₂ X`
      - [ ] Add Sakaguchi phase lag to the rotor solver natively in GA
      - [ ] Audit half-angle convention: rotors use `exp(−e₁₂ θ / 2)`
        - [ ] Regression test against RK45 reference to catch factor-of-2 errors
    - [ ] 4️⃣ Kuramoto-Sakaguchi phase lag for impendence
      - [ ] Add `alpha` (see first task under 0️⃣ Preliminaries) to the config dataclass (scalar or per-edge matrix)
      - [ ] Optional: derive `K_ij` and `alpha_ij` from per-edge `R, L, C` (or `G, B`)
        - [ ] `K_ij ∝ |V_i||V_j||Y_ij|`, `alpha_ij = arctan(G_ij / B_ij)`
      - [ ] Update RK45 reference solver for `sin(θ_j − θ_i − α_ij)`
      - [ ] Update symmetry tracking:
        - [ ] Confirm global U(1) invariance still holds for uniform `alpha`
        - [ ] Disable / flag energy-drift check when `alpha ≠ 0` (no gradient structure)
      - [ ] Test: `alpha = 0` reproduces existing results exactly
      - [ ] Benchmark: critical coupling `K_c` vs. `alpha` sweep
    - [ ] 5️⃣ **Bonus:** ZBW ensemble frequency response
      - [ ] Add a small-amplitude drive-frequency sweep for the external LED drive
      - [ ] Compute complex response `χ(Ω) = Ẑ(Ω) / F̂(Ω)` with `Z(t) = r(t) e^{iψ(t)}`
        - [ ] Reuse existing FFT/PSD utilities
      - [ ] Generate Bode plots (magnitude + phase vs. Ω)
      - [ ] Verify linearity: response scales linearly with drive amplitude in the chosen range
      - [ ] Repeat sweep near and away from critical coupling; look for phase jumps
      - [ ] Publish `χ(Ω)` as a ground-truth transfer function for system-ID benchmarks

      
---
- [ ] Path C
  - [ ] Check TickTick app for overdue tasks.
  - [ ] - [ ] Clean up [Problem 17 coding task notebook](@notebooks/practice-problems/SECTION_C/CODING_TASKS/problem-17-coding-task.ipynb)
  - [ ] Complete problem 18 in [PRACTICE_PROBLEMS.md](@notebooks/practice-problems/PRACTICE_PROBLEMS.md)
  - [ ] Figure out if there is anything else to do in Path C of [LEARNING_GUIDE.md](@docs/ai-generated-research-notebook/LEARNING_GUIDE.md)
  - [ ] **Bonus:** Complete capstone project (see [physical-units-and-crt-clocks.ipyb](@notebooks/capstone-project-notebooks/physical-units-and-crt-clocks.ipynb))   
- [ ] CLI Upgrades
  - [ ] Add CLI command(s) that generate a benchmark 'rundown'.
  - [ ] scriber-core CLI color-coding.
    - [ ] Create color-coding scheme for CLI messages that involve physical units (e.g., some of the printed messages in
      @notebooks/capstone-project-notebooks/physical-units-and-crt-clocks.ipynb ).
    - [ ] Implement eigenscribe signature styles/conventions that are used in this repo.
- [ ] Implement scriber-core workspace
  - [ ] Add color-coding scheme for CLI messages that involve physical units (e.g., some of the printed messages in
      @notebooks/capstone-project-notebooks/physical-units-and-crt-clocks.ipynb ) to `scriber-core`
  - [ ] Implement eigenscribe signature styles/conventions that are used in this repo.
