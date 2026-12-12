# 🧠 Manual Analysis & Reflection Guide
*Welcome back. Use this document as a structured prompt for your brain to engage with the deliverables we built today.*

> ⚠️ **AI-GENERATED CONTENT NOTICE:** This manual analysis guide was generated with the assistance of an AI (Junie).
> **Last Updated:** December 12, 2026 — Updated benchmark and numerical-evidence prompts.

---

## 💚 Check-In: Are You Feeling Spread Too Thin?

Before you dive in, take a breath and answer these questions honestly:

1. **Energy level:** On a scale of 1-10, how much mental energy do you have right now?
   - **7-10:** Great time for deep derivation work (Section B problems).
   - **4-6:** Good time for plotting exercises (Section D) — they're more visual and less abstract.
   - **1-3:** Consider doing the scavenger hunt (Section E) — it's mostly reading code, which is lower cognitive load.

2. **Distraction check:** Are you tempted to update repo infrastructure instead of doing math?
   - If **yes**, remind yourself: **The preprint and understanding come first.** Infrastructure can wait.
   - Pick **one** concrete problem from `../../notebooks/practice-problems/PRACTICE_PROBLEMS.md` and commit to finishing it before touching anything else.

3. **Turbulence check:** If your mind feels scattered, try this:
   - Set a timer for **25 minutes** (Pomodoro).
   - Work on **one single problem** during that time.
   - After the timer, take a **5-minute break** away from the screen.
   - Repeat.

---

## 📋 Part 1: The Deliverable Checklist
*Before you dive into the code, check the outputs of our session.*
- [x] **Benchmarks**: Open `BENCHMARK_RUNDOWN.md` and check the scaling results.
- [ ] **Theory**: Open `LEARNING_GUIDE.md` and read the Bivector Torque derivation.
- [ ] **Practice**: Work through `../../notebooks/practice-problems/PRACTICE_PROBLEMS.md` — start with Section B (Canonical Derivation) for deep math, or Section D (Plotting) for visual learning.
- [~] **Number Theory**: Complete Section C — wrapping up Problem 16 (Bézout's identity), then CRT (Problem 17), coprime failure (Problem 18), and forward-only Positive Rotor Composition (Problem 18b).
- [ ] **Quasi-Periodic & Floquet Walkthrough**: Open `QUASI_PERIODIC_FLOQUET_WALKTHROUGH.md` to code up backward reconstruction metrics and monodromy matrix stability analysis.
- [x] **Visualization**: Look at `../plots/benchmarks/scaling_performance.png` (if you can view images) or from the project root, run `python3 scripts/rigorous_benchmarks.py` again to see the terminal output.
- [ ] **Quantum**: Inspect `../src/kuramoto/quantum/circuit_gen.py` to see the SCF mapping logic.
- [ ] **Scavenger Hunt**: Complete Section E of `../../notebooks/practice-problems/PRACTICE_PROBLEMS.md` to connect the math to the actual code.

---

## 🔍 Part 2: Self-Assessment (The "What I Understand" Check)
*Answer these questions to yourself honestly.*

1. **Mean-Field Work vs. Runtime**: Can I explain why complete-graph field evaluation is $O(N)$, yet the current GA Euler timings are slower than RK45? (Hint: compare the full solver paths and numerical errors, not just asymptotic coupling work.)
2. **The Fluid Flow Analogy**: Can I explain why a "Bivector Torque" is the same thing as "Vorticity" in a fluid? Why does this make sense visually in the streamplots?
3. **The Quantum Bridge**: Do I see the connection between the rotor update $\exp(\Omega \Delta t)$ and the $R_z$ gate in Qiskit? Why did we call it the "Self-Consistent Field" (SCF) approximation?
4. **Lie-Group Integrators (RKMK4 & DOPRI54)**: Which part of the exponential update preserves rotor norm structurally, and why is that separate from the measured convergence order on noncommuting $S^2$ dynamics?
5. **Time-Reversal Reconstruction**: What does the one-second DOPRI54 round-trip test establish, and why does the 50-second RKMK4 test's finite-output check not establish a reconstruction-error bound?
6. **Operational Accessibility vs. Reversibility**: Why does the ordinary Bézout equation $nx + my = 1$ require negative coefficients (inverse rotations) for $m,n > 1$, and how does modular periodic wrapping $nx + my = 1 + kmn$ enable forward-only positive rotor composition ($R(2\pi/77) = R_7^2 R_{11}^8$)?

---

## 🏗️ Part 3: Deep Dive Prompts (The "Hard Parts")
*These are the "Hard Parts." If these are fuzzy, mark them for our next session.*

- **Manifold Constraints & Lie Exp Map**: Why does an exponential update preserve unit rotor norm algebraically, what floating-point error is actually tested, and how does the unprojected RK45 vector-drift example differ from an $S^1$ angle-space solver?
- **FSAL Velocity Caching**: In Dormand-Prince 5(4), why is the 7th stage evaluate identical to the 1st stage of the subsequent step, and how does that save $O(N^2)$ bivector torque calculations?
- **Cartesian Product Manifolds**: How does the product structure $\operatorname{Spin}(n)^N$ allow decoupled per-oscillator rotor updates while enforcing unified ensemble-level error control?
- **Bivector Algebra**: How exactly does the wedge product $v_i \wedge v_{mean}$ represent a physical pull?
- **Positive Rotor Synthesis**: In quantum gates or numerical forward integrators where inverse steps are unavailable, how does modular phase wrapping ($k \ge 1$) guarantee positive integer combinations, and what is the computational cost / gate depth trade-off?

---

## 🎯 Part 4: Your Next Steps — Focused Task List

*Pick **ONE** path below and stick with it. Don't jump between paths.*

### Path A: Deep Math Derivation (High Energy, High Reward)
**Best if:** You have a 7-10 energy level and want to build real understanding.

1. Work through **Problem 13** (Deriving the Coupling Term) on paper.
2. Work through **Problem 14** (Mean-Field Reduction) on paper.
3. Open `RESEARCH_PREPRINT.md` Section 2 and compare your derivation with the written version.
4. **Goal:** You can derive the Kuramoto equation from scratch without looking at notes.

### Path B: Visual Learning Through Plotting (Medium Energy, High Satisfaction)
**Best if:** You want to see what synchronization actually looks like.

1. Open a Jupyter notebook in `notebooks/`.
2. Complete **Problem 19** (Phase Portrait) — run the simulation and plot it.
3. Complete **Problem 20** (Order Parameter Dynamics) — watch R(t) emerge.
4. Complete **Problem 23** (Bifurcation Diagram) — this is the "money plot" for your preprint.
5. **Goal:** You have 3 plots you understand and can explain.

### Path C: Number Theory Foundation (Medium Energy, Builds Confidence)
**Best if:** You want to understand the coprime sampling code in `coprime.py` and discrete rotor algebra.

1. Finish wrapping up **Problem 16** (Bézout's Identity by Hand) — almost done from last week!
2. Complete **Problem 17** (CRT Reconstruction) and **Problem 18** (Why Coprime Matters).
3. Tackle **Problem 18b** (Positive Rotor Composition & Forward-Only Operations) — derive $11x + 7y = 78$ to find $(x, y) = (2, 8)$ and explore the universal solvability proof.
4. Open `src/kuramoto/solvers/coprime.py` and trace `extended_gcd` and `coprime_reconstruct_frequency`.
5. **Goal:** You understand how coprime sampling and rotor composition operate under both unrestricted integer and forward-only modular constraints.

### Path D: Code Scavenger Hunt (Lower Energy, Still Productive)
**Best if:** You're tired but still want to make progress.

1. Complete **Problems 25-28** in Section E of `../../notebooks/practice-problems/PRACTICE_PROBLEMS.md`.
2. Just read the code — no writing required.
3. **Goal:** You can point to the exact lines that implement the math you're learning.

### Path E: Dash App Integration (If You Want to Connect Systems)
**Best if:** You want to see your simulation data in a web interface.

1. From the project root, run:
   ```bash
   python scripts/export_to_dash.py -i data/examples/demo_dataset.npz -o kuramoto_export.json
   ```
2. Load the output into your `kuramoto-dash-app` project.
3. **Goal:** Your simulation data appears in the Dash dashboard.

---

## ⚠️ Important Reminders

- **The preprint and understanding come first.** Infrastructure updates, CLI styling, and repo maintenance can wait.
- **If you feel yourself drifting toward "updating everything,"** stop and ask: "Does this move me closer to a preprint I understand?" If not, put it down.
- **AI-generated notebooks go in `notebooks/ai_generated/`.** Anything you code yourself goes in `notebooks/practice-problems/` or the main notebook folder. This keeps your work honest.
- **One problem at a time.** Don't try to do everything. Finish one problem, check the solution, feel good about it, then move to the next.

---
*Signed, Junie.*
