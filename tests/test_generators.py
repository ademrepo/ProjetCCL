import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "dfs"))

from generateur import (image_aleatoire, damier, points_isoles, bloc_plein,
                        serpentin, rectangles, densite, jeu_standard)
from dfs_iteratif import dfs_iteratif


def dimensions(I):
    return len(I), len(I[0])


def que_des_0_et_1(I):
    return all(v in (0, 1) for ligne in I for v in ligne)


for H, W in [(1, 1), (5, 8), (30, 20)]:
    for I in [image_aleatoire(H, W, 0.5), damier(H, W), points_isoles(H, W),
              bloc_plein(H, W), serpentin(H, W), rectangles(H, W, 5)]:
        assert dimensions(I) == (H, W)
        assert que_des_0_et_1(I)
print("dimensions et valeurs : OK")

assert image_aleatoire(20, 20, 0.5, seed=7) == image_aleatoire(20, 20, 0.5, seed=7)
assert image_aleatoire(20, 20, 0.5, seed=1) != image_aleatoire(20, 20, 0.5, seed=2)
assert rectangles(20, 20, 5, seed=3) == rectangles(20, 20, 5, seed=3)
print("meme graine = meme image : OK")

assert image_aleatoire(10, 10, 0) == [[0] * 10 for _ in range(10)]
assert image_aleatoire(10, 10, 1) == [[1] * 10 for _ in range(10)]
assert abs(densite(image_aleatoire(100, 100, 0.3)) - 0.3) < 0.05
print("densite : OK")

assert damier(2, 2) == [[0, 1], [1, 0]]
assert points_isoles(3, 3) == [[1, 0, 1], [0, 0, 0], [1, 0, 1]]
assert serpentin(5, 4) == [[1, 1, 1, 1], [0, 0, 0, 1], [1, 1, 1, 1], [1, 0, 0, 0], [1, 1, 1, 1]]
print("petites formes ecrites a la main : OK")

N = 12
nb_noirs = sum(sum(ligne) for ligne in damier(N, N))
assert dfs_iteratif(damier(N, N), 4)[1] == nb_noirs
assert dfs_iteratif(damier(N, N), 8)[1] == 1
nb_points = ((N + 1) // 2) ** 2
assert dfs_iteratif(points_isoles(N, N), 4)[1] == nb_points
assert dfs_iteratif(points_isoles(N, N), 8)[1] == nb_points
assert dfs_iteratif(bloc_plein(N, N), 4)[1] == 1
for H, W in [(10, 10), (11, 7), (6, 9)]:
    assert dfs_iteratif(serpentin(H, W), 4)[1] == 1
print("nombre de groupes attendu (damier, points, bloc, serpentin) : OK")

jeu = jeu_standard(20)
assert len(jeu) == 10
assert all(dimensions(I) == (20, 20) for _, I in jeu)
print("jeu_standard : OK")
