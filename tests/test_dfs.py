import pytest

from ccl import ALGORITHMS, verifier
from ccl.dfs import dfs_aplati, dfs_iteratif, dfs_marquage, dfs_recursif
from ccl.generators import jeu_standard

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
VARIANTES = [dfs_aplati, dfs_marquage]
VERSIONS = [dfs_iteratif, dfs_recursif] + VARIANTES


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


@pytest.mark.parametrize("f", VARIANTES)
@pytest.mark.parametrize("c", [4, 8])
@pytest.mark.parametrize("taille", [1, 7, 60])
def test_variantes_identiques_au_dfs_iteratif(f, c, taille):
    for nom, image in jeu_standard(taille):
        copie = [ligne[:] for ligne in image]
        labels, n = f(image, c)
        assert verifier(image, labels, c, n) == (True, "OK"), nom
        assert (labels, n) == dfs_iteratif(image, c), nom
        assert image == copie, nom


@pytest.mark.parametrize("f", VARIANTES)
@pytest.mark.parametrize("H, W", [(1, 25), (25, 1), (3, 40), (40, 3)])
def test_variantes_sur_images_non_carrees(f, H, W):
    image = [[1 if (i * 7 + j * 3) % 5 < 3 else 0 for j in range(W)] for i in range(H)]
    for c in (4, 8):
        assert f(image, c) == dfs_iteratif(image, c)


@pytest.mark.parametrize("f", VARIANTES)
def test_variantes_connexite_invalide(f):
    with pytest.raises(ValueError):
        f([[1]], 6)


def test_variantes_enregistrees_pour_le_benchmark_et_les_tests_croises():
    assert {"dfs_aplati", "dfs_marquage"} <= set(ALGORITHMS)

