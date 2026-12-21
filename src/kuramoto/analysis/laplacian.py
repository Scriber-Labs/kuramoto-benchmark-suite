# src/kuramoto/analysis/laplacian.py
"""
laplacian.py

Utilities for constructing, validating, and pseudoinverting graph Laplacians.

The module works with dense NumPy arrays representing finite, undirected, weighted graphs. Its functions use the
combinatorial Laplacian convention ``L = D - A``, where ``A`` is the adjacency matrix with self-loop weights removed and
``D`` is the diagonal matrix of weighted node degrees.

Functions
---------
laplacian_from_adjacency
    Validate and symmetrize a nonnegative adjacency matrix, ignore its diagonal self-loop weights, and return its
    float64 combinatorial Laplacian.
validate_laplacian
    Check that a candidate Laplacian is finite, square, approximately symmetric, has nonpositive off-diagonal entries,
    and has row sums close to zero. Accepted near-symmetric inputs are symmetrized; other tolerated deviations are not
    repaired.
laplacian_pseudoinverse
    Reconstruct a Laplacian from accepted off-diagonal weights and compute its dense Moore-Penrose pseudoinverse. The
    graph must be connected (a single-node graph is handled as a zero matrix), and its algebraic connectivity must be
    resolvable at floating-point precision.

Inputs are converted to floating-point arrays, and the input arrays are not modified. Invalid matrix structure or graph
conditions raise ``ValueError``. The pseudoinverse routine clips tolerance-level positive off-diagonal noise when
reconstructing the Laplacian, recomputes its diagonal, and rejects spectra whose second-smallest eigenvalue is
numerically indistinguishable from zero.

Run this module directly to execute its lightweight smoke tests.

Author: Eigenscribe
Date: December 20, 2026
Last Update: December 21, 2026
"""

from __future__ import annotations

import networkx as nx
import numpy as np
from eigenscribe.frontend import GRADIENT_PRESETS
from numpy.typing import NDArray

# ------------------------------------------------------------------------------
# 🎭 Type Aliases
# ------------------------------------------------------------------------------

FloatArray = NDArray[np.float64]

# ------------------------------------------------------------------------------
# 1️⃣ Core Definitions
# -----------------------------------------------------------------------------------------------------------

def laplacian_from_adjacency(adjacency: NDArray) -> FloatArray:
    """Construct the combinatorial Laplacian of an undirected graph.

    Converts the input to a floating-point array and checks that it is a finite,
    nonnegative, nonempty square matrix that is symmetric within a relative
    tolerance. Accepted near-symmetric inputs are symmetrized before computing
    the Laplacian. Self-loop weights are ignored, and the input array is not
    modified.

    Parameters
    ----------
    adjacency : NDArray
        Weighted adjacency matrix of an undirected graph. Entries must be finite
        and nonnegative; the matrix must be square and symmetric within the
        validation tolerance.

    Returns
    -------
    FloatArray
        The float64 combinatorial Laplacian, computed as ``D - A`` after
        symmetrizing the adjacency matrix and setting its diagonal to zero;
        ``D`` is the diagonal matrix of the resulting row sums.

    Raises
    ------
    ValueError
        If the input is empty, nonsquare, contains nonfinite or negative
        entries, or is not symmetric within the validation tolerance.
    """
    a = np.asarray(adjacency, dtype=float)
    if a.ndim != 2 or a.shape[0] != a.shape[1] or a.shape[0] == 0:
        raise ValueError("adjacency must be a nonempty square matrix")
    if not np.isfinite(a).all() or np.any(a < 0):
        raise ValueError("adjacency must be finite and nonnegative")
    if not np.allclose(a, a.T, rtol=1e-12, atol=0):
        raise ValueError("adjacency must be symmetric")
    a = (a + a.T) / 2
    a = a.copy()
    np.fill_diagonal(a, 0)  # Self-loops do not contribute.
    return np.diag(a.sum(axis=1)) - a

def validate_laplacian(laplacian: NDArray) -> FloatArray:
    """Validate and symmetrize a Laplacian matrix.

    Checks that the input is a finite, nonempty square matrix that is symmetric
    within a scale-dependent tolerance, has nonpositive off-diagonal entries
    within tolerance, and has row sums close to zero. Accepted near-symmetric
    inputs are symmetrized. Other tolerance-level deviations are left unchanged;
    this function does not otherwise repair violations of the Laplacian
    conditions. The input array is not modified.

    Parameters
    ----------
    laplacian : NDArray
        Candidate finite, nonempty square Laplacian matrix. It may contain small
        floating-point deviations from exact symmetry, nonpositive off-diagonal
        entries, or zero row sums within the validation tolerances.

    Returns
    -------
    FloatArray
        The symmetrized float64 matrix, after successful validation.

    Raises
    ------
    ValueError
        If the input is empty, nonsquare, nonfinite, insufficiently symmetric,
        has positive off-diagonal entries beyond tolerance, or has row sums
        outside the allowed tolerance.
    """
    lap = np.asarray(laplacian, dtype=float)
    if lap.ndim != 2 or lap.shape[0] != lap.shape[1] or lap.shape[0] == 0:
        raise ValueError("Laplacian must be a nonempty square matrix")
    if not np.isfinite(lap).all():
        raise ValueError("Laplacian must be finite")
    scale = np.max(np.abs(lap))
    atol = 1e-12 * scale
    if not np.allclose(lap, lap.T, rtol=0, atol=atol):
        raise ValueError("Laplacian must be symmetric")
    off = lap.copy()
    np.fill_diagonal(off, 0)
    if np.any(off > atol) or not np.allclose(lap.sum(axis=1), 0, rtol=0, atol=atol * len(lap)):
        raise ValueError("invalid Laplacian signs or row sums")
    return (lap + lap.T) / 2

def laplacian_pseudoinverse(laplacian: NDArray) -> FloatArray:
    """Compute the dense Moore-Penrose pseudoinverse of a connected graph Laplacian.

    Validates the input with :func:`validate_laplacian`, then constructs an
    exact Laplacian from its off-diagonal weights: tolerated positive
    off-diagonal noise is clipped to zero, and the diagonal is recomputed from
    the resulting row sums. This makes the zero eigenvalue and row-sum
    constraints exact up to floating-point arithmetic. The graph must be
    connected, and its algebraic connectivity must be numerically resolvable.
    The input array is not modified.

    Parameters
    ----------
    laplacian : NDArray
        Candidate finite, nonempty square Laplacian matrix. It must be
        symmetric within tolerance, have nonpositive off-diagonal entries
        within tolerance, and have row sums close to zero.

    Returns
    -------
    FloatArray
        Dense float64 Moore-Penrose pseudoinverse of the connected Laplacian
        reconstructed from the accepted off-diagonal weights.

    Raises
    ------
    ValueError
        If the input is not a valid Laplacian, represents a disconnected graph,
        or has algebraic connectivity too small to distinguish reliably from
        zero at floating-point precision.
    """
    lap = validate_laplacian(laplacian)
    n = len(lap)
    if n == 1:
        return np.zeros((1, 1))

    weights = np.maximum(-lap, 0.0)
    np.fill_diagonal(weights, 0.0)
    lap = np.diag(weights.sum(axis=1)) - weights
    if not nx.is_connected(nx.from_numpy_array(weights)):
        raise ValueError("laplacian_pseudoinverse requires a connected graph")

    values, vectors = np.linalg.eigh(lap)
    cutoff = np.finfo(float).eps * n * np.max(np.abs(values))
    if values[1] <= cutoff:
        raise ValueError("Laplacian algebraic connectivity is numerically unresolved")
    return (vectors[:, 1:] / values[1:]) @ vectors[:, 1:].T

# -----------------------------------------------------------------------------------------------------------
# 💨 Smoke tests / example usage
# -----------------------------------------------------------------------------------------------------------
from eigenscribe.frontend import GRADIENT_PRESETS, multi_gradient

def _run_smoke_test() -> None:
    """
    Sanity check for spectral tools.
    """
    print(
          "💨 " +
          multi_gradient(
        "Running spectral analysis smoke tests...",
               GRADIENT_PRESETS["eigenscribe"],
               golden_ratio_scale=True,
        )
    )

    adjacency = np.array(
        [
            [5.0, 1.0, 0.0],
            [1.0, 0.0, 2.0],
            [0.0, 2.0, 7.0],
        ]
    )
    laplacian = laplacian_from_adjacency(adjacency)
    expected_laplacian = np.array(
        [
            [1.0, -1.0, 0.0],
            [-1.0, 3.0, -2.0],
            [0.0, -2.0, 2.0],
        ]
    )
    np.testing.assert_allclose(laplacian, expected_laplacian)
    np.testing.assert_allclose(validate_laplacian(laplacian), laplacian)

    inverse = laplacian_pseudoinverse(laplacian)
    np.testing.assert_allclose(
        laplacian @ inverse @ laplacian, laplacian, rtol=0.0, atol=1e-12
    )
    np.testing.assert_allclose(inverse, inverse.T, rtol=0.0, atol=1e-12)
    np.testing.assert_array_equal(
        laplacian_pseudoinverse(np.zeros((1, 1))), np.zeros((1, 1))
    )

    disconnected_laplacian = np.array(
        [
            [1.0, -1.0, 0.0],
            [-1.0, 1.0, 0.0],
            [0.0, 0.0, 0.0],
        ]
    )
    try:
        laplacian_pseudoinverse(disconnected_laplacian)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected a disconnected graph to be rejected")

    print(
        "✅ " +
        multi_gradient(
        "All Laplacian smoke test passed.",
               GRADIENT_PRESETS["aurora"],
               golden_ratio_scale=True,
        )
    )

# -----------------------------------------------------------------------------------------------------------
# 🔥 Entry point
# -----------------------------------------------------------------------------------------------------------

def main() -> None:
    """
    Main entry point for smoke tests.
    """
    _run_smoke_test()

if __name__ == "__main__":
    main()
