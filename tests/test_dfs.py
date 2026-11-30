import pytest

from ccl.dfs import dfs_iteratif, dfs_recursif

I = [
    [1, 1, 0, 0, 1, 0],
    [1, 0, 0, 1, 1, 0],
    [0, 0, 0, 0, 0, 0],
    [1, 1, 0, 1, 0, 0],
    [0, 1, 0, 1, 1, 0],
]
L_ATTENDU = [
    [1, 1, 0, 0, 2, 0],
    [1, 0, 0, 2, 2, 0],
    [0, 0, 0, 0, 0, 0],
    [3, 3, 0, 4, 0, 0],
    [0, 3, 0, 4, 4, 0],
]
DIAGONALE = [[1, 0], [0, 1]]
VERSIONS = [dfs_iteratif, dfs_recursif]


@pytest.mark.parametrize("f", VERSIONS)
@pytest.mark.parametrize("c", [4, 8])
def test_exemple_enonce(f, c):
    assert f(I, c) == (L_ATTENDU, 4)


@pytest.mark.parametrize("f", VERSIONS)
def test_cas_limites(f):
    assert f(DIAGONALE, 4) == ([[1, 0], [0, 2]], 2)
    assert f(DIAGONALE, 8) == ([[1, 0], [0, 1]], 1)
    assert f([], 4) == ([], 0)
    assert f([[0, 0], [0, 0]], 8) == ([[0, 0], [0, 0]], 0)
    assert f([[1, 1], [1, 1]], 4) == ([[1, 1], [1, 1]], 1)
    assert f([[1]], 4) == ([[1]], 1)
