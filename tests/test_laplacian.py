from __future__ import annotations

import numpy as np
import pytest

from kuramoto.analysis.laplacian import (
    laplacian_from_adjacency,
    laplacian_pseudoinverse,
)


def test_laplacian_from_adjacency_ignores_self_loops() -> None:
    adjacency = np.array([[5.0, 2.0], [2.0, 7.0]])

    actual = laplacian_from_adjacency(adjacency)

    np.testing.assert_array_equal(actual, [[2.0, -2.0], [-2.0, 2.0]])


def test_pseudoinverse_canonicalizes_tolerance_level_row_sum_error() -> None:
    laplacian = np.array(
        [
            [1.0, -1.0, 0.0],
            [-1.0, 2.0, -1.0],
            [0.0, -1.0, 1.0],
        ]
    )
    noisy_laplacian = laplacian.copy()
    noisy_laplacian[0, 0] += 5e-12
    original = noisy_laplacian.copy()

    actual = laplacian_pseudoinverse(noisy_laplacian)
    expected = laplacian_pseudoinverse(laplacian)

    np.testing.assert_allclose(actual, expected, rtol=0.0, atol=1e-12)
    np.testing.assert_array_equal(noisy_laplacian, original)


def test_pseudoinverse_satisfies_moore_penrose_identities() -> None:
    laplacian = np.array(
        [
            [1.0, -1.0, 0.0],
            [-1.0, 2.0, -1.0],
            [0.0, -1.0, 1.0],
        ]
    )

    inverse = laplacian_pseudoinverse(laplacian)

    np.testing.assert_allclose(laplacian @ inverse @ laplacian, laplacian, atol=1e-12)
    np.testing.assert_allclose(inverse @ laplacian @ inverse, inverse, atol=1e-12)
    np.testing.assert_allclose(inverse, inverse.T, atol=1e-12)


def test_pseudoinverse_of_single_node_graph_is_zero() -> None:
    np.testing.assert_array_equal(
        laplacian_pseudoinverse(np.zeros((1, 1))), np.zeros((1, 1))
    )


def test_pseudoinverse_rejects_disconnected_graph() -> None:
    laplacian = np.diag([1.0, 1.0, 0.0])
    laplacian[0, 1] = -1.0
    laplacian[1, 0] = -1.0

    with pytest.raises(ValueError, match="requires a connected graph"):
        laplacian_pseudoinverse(laplacian)


def test_pseudoinverse_rejects_numerically_unresolved_weak_bridge() -> None:
    weights = np.array(
        [
            [0.0, 1.0, 0.0],
            [1.0, 0.0, 1e-18],
            [0.0, 1e-18, 0.0],
        ]
    )
    laplacian = np.diag(weights.sum(axis=1)) - weights

    with pytest.raises(
        ValueError, match="algebraic connectivity is numerically unresolved"
    ):
        laplacian_pseudoinverse(laplacian)
