import os
import sys

ICI = os.path.dirname(__file__)
for dossier in ("dfs", "generateur", "verificateur"):
    sys.path.insert(0, os.path.join(ICI, "..", dossier))

from propagation import propagation
from dfs_iteratif import dfs_iteratif
from generateur import jeu_standard, image_aleatoire
from verificateur import verifier

I = [[1, 1, 0, 0, 1, 0],
     [1, 0, 0, 1, 1, 0],
     [0, 0, 0, 0, 0, 0],
     [1, 1, 0, 1, 0, 0],
     [0, 1, 0, 1, 1, 0]]
L_ATTENDU = [[1, 1, 0, 0, 2, 0],
             [1, 0, 0, 2, 2, 0],
             [0, 0, 0, 0, 0, 0],
             [3, 3, 0, 4, 0, 0],
             [0, 3, 0, 4, 4, 0]]
for c in (4, 8):
    assert propagation(I, c) == (L_ATTENDU, 4)
print("exemple de l'enonce : OK")

D = [[1, 0], [0, 1]]
assert propagation(D, 4) == ([[1, 0], [0, 2]], 2)
assert propagation(D, 8) == ([[1, 0], [0, 1]], 1)
assert propagation([], 4) == ([], 0)
assert propagation([[0, 0], [0, 0]], 8) == ([[0, 0], [0, 0]], 0)
assert propagation([[1, 1], [1, 1]], 4) == ([[1, 1], [1, 1]], 1)
print("cas limites : OK")

L, n = propagation([[1, 1, 0, 1]], 4, renumeroter=False)
assert L == [[1, 1, 0, 3]] and n == 2
assert verifier([[1, 1, 0, 1]], L, 4, n)[0]
print("sans renumeroter, numeros avec trous mais valides : OK")

for taille in (10, 25, 40):
    for nom, img in jeu_standard(taille, seed=2):
        for c in (4, 8):
            res, n = propagation(img, c)
            ok, msg = verifier(img, res, c, n)
            assert ok, (nom, c, msg)
            assert (res, n) == dfs_iteratif(img, c), (nom, c)
print("verifie et identique au DFS sur le jeu standard : OK")

for seed in range(30):
    img = image_aleatoire(20, 20, 0.5, seed)
    for c in (4, 8):
        assert propagation(img, c) == dfs_iteratif(img, c)
print("identique au DFS sur 30 images aleatoires : OK")
