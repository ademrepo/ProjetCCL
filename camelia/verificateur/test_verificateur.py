import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "dfs"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "generateur"))

from verificateur import verifier
from generateur import image_aleatoire, jeu_standard
from dfs_iteratif import dfs_iteratif
from dfs_recursif import dfs_recursif


def doit_echouer(I, L, controle, connexite=4, n=None):
    ok, msg = verifier(I, L, connexite, n)
    assert not ok and controle in msg, (controle, ok, msg)


I = [[1, 1, 0, 0, 1, 0],
     [1, 0, 0, 1, 1, 0],
     [0, 0, 0, 0, 0, 0],
     [1, 1, 0, 1, 0, 0],
     [0, 1, 0, 1, 1, 0]]
L = [[1, 1, 0, 0, 2, 0],
     [1, 0, 0, 2, 2, 0],
     [0, 0, 0, 0, 0, 0],
     [3, 3, 0, 4, 0, 0],
     [0, 3, 0, 4, 4, 0]]
for c in (4, 8):
    assert verifier(I, L, c, 4) == (True, "OK")
print("exemple de l'enonce : OK")

assert verifier([[1, 1, 0, 1]], [[1, 1, 0, 5]])[0]
assert verifier([], [])[0]
assert verifier([[0, 0], [0, 0]], [[0, 0], [0, 0]], 8, 0)[0]
print("cas valides (numeros avec trous, image vide, tout a 0) : OK")

doit_echouer([[1, 1], [0, 0]], [[1, 1]], "taille")
doit_echouer([[1, 1], [0, 0]], [[1, 1], [0]], "taille")
doit_echouer([[1, 1, 0, 1]], [[1, 0, 0, 2]], "Controle 1")
doit_echouer([[1, 0, 0, 1]], [[1, 7, 0, 2]], "Controle 2")
doit_echouer([[1, 1, 0, 1]], [[1, 2, 0, 3]], "Controle 3")
doit_echouer([[1, 1, 0, 1]], [[1, 1, 0, 1]], "Controle 4")
doit_echouer([[1, 1, 0, 1]], [[1, 1, 0, 2]], "nombre annonce", n=3)
print("chaque controle attrape son erreur : OK")

D = [[1, 0], [0, 1]]
assert verifier(D, [[1, 0], [0, 2]], 4)[0]
assert verifier(D, [[1, 0], [0, 1]], 8)[0]
doit_echouer(D, [[1, 0], [0, 1]], "Controle 4", connexite=4)
doit_echouer(D, [[1, 0], [0, 2]], "Controle 3", connexite=8)
print("diagonale (4 et 8 voisins) : OK")

for taille in (10, 25):
    for nom, img in jeu_standard(taille, seed=1):
        for c in (4, 8):
            for algo in (dfs_iteratif, dfs_recursif):
                res, n = algo(img, c)
                ok, msg = verifier(img, res, c, n)
                assert ok, (nom, c, algo.__name__, msg)
print("les 2 DFS verifies sur le jeu standard : OK")

rng = random.Random(0)
nb_cas = 0
for seed in range(40):
    img = image_aleatoire(15, 15, rng.choice([0.3, 0.5, 0.7]), seed)
    for c in (4, 8):
        res, n = dfs_iteratif(img, c)
        noirs = [(i, j) for i in range(15) for j in range(15) if img[i][j] == 1]
        if not noirs:
            continue
        i, j = rng.choice(noirs)
        faux = [r[:] for r in res]
        faux[i][j] = 0
        assert not verifier(img, faux, c)[0]
        if n >= 2:
            autre = rng.choice([k for k in range(1, n + 1) if k != res[i][j]])
            faux = [r[:] for r in res]
            faux[i][j] = autre
            assert not verifier(img, faux, c)[0]
        nb_cas += 1
print("resultats volontairement abimes, tous detectes (", nb_cas, "cas ) : OK")
