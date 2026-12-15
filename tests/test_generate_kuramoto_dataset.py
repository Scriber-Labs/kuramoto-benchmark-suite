import numpy as np

import kuramoto
from kuramoto.api import generate_kuramoto_dataset


def test_version():
    assert kuramoto.__version__ == "2.1.1"


def test_determinism():
    omega = np.ones(10)
    d1 = generate_kuramoto_dataset(10, omega, 1.0, 100, 0.01, seed=27)
    d2 = generate_kuramoto_dataset(10, omega, 1.0, 100, 0.01, seed=27)
    assert np.allclose(d1["theta"], d2["theta"])


def test_default_seed_matches_27():
    omega = np.ones(10)
    default_seed = generate_kuramoto_dataset(10, omega, 1.0, 100, 0.01)
    explicit_seed = generate_kuramoto_dataset(10, omega, 1.0, 100, 0.01, seed=27)
    assert np.allclose(default_seed["theta"], explicit_seed["theta"])


def test_immutability():
    omega = np.ones(10)
    omega_copy = omega.copy()
    generate_kuramoto_dataset(10, omega, 1.0, 10, 0.01)
    assert np.allclose(omega, omega_copy)


def test_shapes():
    omega = np.ones(10)
    data = generate_kuramoto_dataset(10, omega, 1.0, 20, 0.1)
    assert data["theta"].shape == (20, 10)


def test_solvers_and_symmetry():
    omega = np.ones(5)
    for solver in [
        "rk45",
        "euler",
        "rotor",
        "euler_fast",
        "euler_geometric",
        "fast_euler",
        "euler_standard",
        "vectorized_geometric",
        "rkmk4",
        "dopri54",
        "midpoint",
        "predictor_corrector",
        "adaptive",
        "quantum",
        "quantum_expectation",
        "quantum_shot_sampling",
    ]:
        data = generate_kuramoto_dataset(
            5, omega, 1.0, 20, 0.05, solver=solver, symmetry_metrics=True, seed=27
        )
        assert data["theta"].shape == (20, 5)
        if solver != "rk45":
            assert "global_phase_invariant" in data
            assert data["global_phase_invariant"] is True
