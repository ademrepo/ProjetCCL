# Étiquetage des composantes connexes (CCL)

Projet d'Algorithmique et Complexité, M1 MIV, USTHB.

On donne le même numéro à tous les pixels d'un même objet d'une image binaire, en 4 ou 8-connexité, avec plusieurs algorithmes comparés entre eux.

## Arborescence

```
ccl/                    le package
  __init__.py           ALGORITHMS : nom -> fonction
  common.py             voisinages 4/8, validation d'une image binaire
  dfs.py                DFS itératif, récursif et deux variantes optimisées
  union_find.py         Union-Find naïf et optimisé ; comptage ligne par ligne (bonus)
  label_propagation.py  méthode naïve par balayages répétés
  generators.py         images de test
  verifier.py           vérificateur d'un étiquetage
benchmark/              run_benchmarks.py, plots.py, profilage.py, environnement.py, results/
tests/                  tests pytest, dont les tests croisés (test_registry.py)
docs/                   documentation et complexité
demos/                  pages HTML interactives
```

## Installation

Python 3.9 ou plus récent. Depuis la racine :

```
pip install -r requirements.txt
pip install -e .
```

## Utilisation

```python
from ccl import ALGORITHMS

image = [[1, 1, 0],
         [0, 0, 1]]
labels, nombre = ALGORITHMS["union_find"](image, connectivity=8)
```

Tous les algorithmes ont la même interface : `f(image, connectivity=4) -> (labels, nb_composantes)`.

- `image` : liste de listes de 0 et 1 (0 = fond, 1 = objet), sans NumPy.
- `labels` : mêmes dimensions, fond à 0, composantes numérotées 1..k dans l'ordre de lecture ligne par ligne.
- Noms disponibles : `dfs_iteratif`, `dfs_recursif`, `dfs_aplati`, `dfs_marquage`, `union_find_naif`, `union_find`, `propagation`.

Les algorithmes supposent une image valide (garantie par l'énoncé). `ccl.valider_image_binaire(image)` refuse les valeurs autres que 0 et 1 et les lignes de longueurs différentes ; le vérificateur et les tests l'utilisent.

`dfs_recursif`, appelé directement, lève une `RecursionError` sur les grandes composantes (limite de Python). Le benchmark utilise un thread à grande pile.

Le bonus `compter_composantes_ligne_par_ligne(image, connectivity)` renvoie seulement le nombre de composantes, avec une mémoire de travail en O(min(h, w)).

## Tests

```
pytest
```

## Benchmark

```
python -m benchmark.run_benchmarks --rapide     # essai rapide
python -m benchmark.run_benchmarks              # mesures complètes (long)
python -m benchmark.profilage                   # profilage ligne par ligne
```

Résultats dans `benchmark/results/`. Méthode et limites : [docs/benchmark.md](docs/benchmark.md).

## Ajouter un algorithme

1. Écrire `mon_algo(image, connectivity=4)` dans un module de `ccl/`. La fonction renvoie `(labels, nb_composantes)` et lève `ValueError` si la connexité n'est ni 4 ni 8.
2. L'importer dans `ccl/__init__.py` et ajouter **une ligne** dans `ALGORITHMS` : `"mon_algo": mon_algo,`.

Les tests croisés, le test du vérificateur et le benchmark le prennent alors en compte. Si la signature diffère, ajouter un petit adaptateur dans `ccl/__init__.py`. Sur les graphes, un nouvel algorithme est tracé en gris ; on peut lui donner une couleur et un marqueur dans `STYLES` (`benchmark/plots.py`).

## Documentation

- [DFS](docs/dfs.md) : fonctionnement, complexité, questions fréquentes
- [Complexité de l'Union-Find](docs/complexite_union_find.md)
- [Fiche d'explications Union-Find](docs/explications_union_find.md)
- [Complexité de la propagation](docs/complexite_propagation.md)
- [Benchmark](docs/benchmark.md)
- [Démo DFS pas à pas](demos/dfs_pas_a_pas.html) (à ouvrir dans un navigateur)

## Auteurs et licence

Groupe : [Membre 1], [Membre 2], [Membre 3], [Membre 4], [Membre 5], [Membre 6].

Licence [MIT](LICENSE).
