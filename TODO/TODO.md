# ✅ TODO.md

- [x] Add a dim-3 predictor-corrector regression test for bivector method-name drift (`tests/test_ga_rotor_invariants.py::test_step_predictor_corrector_dim3_is_finite`).
- [x] Correct the 3D rotor-to-vector coupling map and measure RKMK4/DOPRI54 convergence against DOP853; both show second order in the tested S² case.
- [ ] 🪬 SANITY_CHECKS:  [`sanity_checks.md`](@TODO/docs/SANITY_CHECKS/sanity-checks.md)
- [ ] 🚨 START HERE
  - [x] Update project ['README.md'](@README.md) with the verified benchmark, quantum-circuit, φ-Shield, and test-suite caveats
  - [ ] Go through markdown notes in [`effective_resistance.ipynb`](@notebooks/effective_resistance.ipynb) and make sure
    you understand the math.
  - [ ] Impendence & Phasor Extensions
    - [ ] 0️⃣  Preliminaries
      - [x] Search `config.py`, `solvers/`, and `KuramotoModel._rhs`; no phase-lag parameter exists.
      - [x] Not applicable: no existing phase-lag references need renaming to `alpha`.
    - [ ] 1️⃣  (Graph) Analysis: Effective resistance of a network
      - [ ] Graph analysis preliminary tasks
        - [ ] Locate your graph-theory analysis functions
        - [ ] Decide whether to relocate them.
        - [ ] Relocate them if you decide to.
        - [ ] Check to see whether a function(s) for computing the graph Laplacian and other graph-Laplacian related
          measures already exists.
          - [ ] Create function(s) for computing the graph Laplacian if it already doesn't exist 
          - [ ] Create other graph Laplacian-related functions wherever graph Laplacian is defined in `../src`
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
        of valid networks - i.e., parameters give result in synchronized states over long horizon); use RK45 or DOP853
        reference trajectories for phase-sensitive classification rather than coarse GA Euler output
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
    - [ ] 2️⃣  [🤖☀️ Impedance in the Kuramoto Benchmark Suite](@TODO/docs/impendence.md) in Obsidian.
        - [ ] Create a Renzo version note in Obsidian
        - [ ] 🎗️Update Markdown Rundown
        - [ ] Start writing Renzo version in Obsidian note
        - [ ] Decide when to pause writing Renzo version
        - [ ] 🎗️ Update Markdown Rundown
        - [ ] Iterate on Renzo version (while taking breaks!) and make sure to update Markdown Rundown in the 
          [source document](@TODO/docs/impendence.md) until goals/tasks are completed
    - [ ] 3️⃣ Impedance in the GA rotor solver
      - [ ] Represent impedance in the even subalgebra of Cl(2,0): `Z = R + e₁₂ X`
      - [ ] Add Sakaguchi phase lag to the rotor solver natively in GA
      - [ ] Audit half-angle convention: rotors use `exp(−e₁₂ θ / 2)`
        - [x] Regression test against DOP853 reference to catch factor-of-2 errors (`tests/test_rigorous_benchmarks.py::test_rotor_half_angle_matches_dop853_for_uncoupled_oscillators`)
    - [ ] 4️⃣ Kuramoto-Sakaguchi phase lag for impendence
      - [ ] Add `alpha` (see first task under 0️⃣ Preliminaries) to the config dataclass (scalar or per-edge matrix)
      - [ ] Optional: derive `K_ij` and `alpha_ij` from per-edge `R, L, C` (or `G, B`)
        - [ ] `K_ij ∝ |V_i||V_j||Y_ij|`, `alpha_ij = arctan(G_ij / B_ij)`
      - [x] Centralize the unlagged deterministic RHS in `kuramoto.model._kuramoto_rhs` and use it in `KuramotoModel._rhs`, `rhs_pairwise`, and `rhs_mean_field`; extend this shared function with α when the phase-lag feature is implemented.
      - [ ] Update symmetry tracking:
        - [ ] Confirm global U(1) invariance still holds for uniform `alpha`
        - [ ] Disable / flag energy-drift check when `alpha ≠ 0` (no gradient structure)
      - [ ] Test: `alpha = 0` reproduces existing results exactly
      - [ ] Benchmark: critical coupling `K_c` vs. `alpha` sweep
    - [ ] 5️⃣ **Bonus:** ZBW ensemble frequency response
      - [ ] Add a small-amplitude drive-frequency sweep for the external LED drive; use RK45 or DOP853 rather than coarse GA Euler for phase-sensitive response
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
  - [x] Review and correct the benchmark, norm-tolerance, and quantum-depth claims in [LEARNING_GUIDE.md](@docs/ai-generated-research-notebook/LEARNING_GUIDE.md); unrelated Path C exercises remain separate
  - [ ] **Bonus:** Complete capstone project (see [physical-units-and-crt-clocks.ipyb](@notebooks/capstone-project-notebooks/physical-units-and-crt-clocks.ipynb))   
- [ ] CLI Upgrades
  - [ ] Add a CLI command that generates the benchmark rundown by wrapping `run_rigorous_benchmarks()` and `update_report_table()`.
  - [ ] scriber-core CLI color-coding.
    - [ ] Create color-coding scheme for CLI messages that involve physical units (e.g., some of the printed messages in
      @notebooks/capstone-project-notebooks/physical-units-and-crt-clocks.ipynb ).
    - [ ] Implement eigenscribe signature styles/conventions that are used in this repo.
- [ ] Implement scriber-core workspace
  - [ ] Add color-coding scheme for CLI messages that involve physical units (e.g., some of the printed messages in
      @notebooks/capstone-project-notebooks/physical-units-and-crt-clocks.ipynb ) to `scriber-core`
  - [ ] Implement eigenscribe signature styles/conventions that are used in this repo.
