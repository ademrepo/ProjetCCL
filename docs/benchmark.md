# Benchmark : méthode et limites

```
python -m benchmark.run_benchmarks --rapide     # essai : tailles 20 et 50, 3 répétitions, 2 graines
python -m benchmark.run_benchmarks              # tailles 50, 100, 200, 500, 1000
python -m benchmark.plots                       # refait les graphes à partir du csv
```

Options : `--tailles`, `--algos`, `--repetitions`, `--graines`, `--delai`, `--sans-tracemalloc`, `--sans-graphes`, `--sorties`.

## Ce qui est mesuré

Chaque algorithme de `ALGORITHMS`, en 4 et 8-connexité, sur les 10 images du jeu standard (5 densités aléatoires, damier, points isolés, bloc plein, serpentin, rectangles).

Chaque cas tourne dans un **processus séparé**, dans cet ordre :

1. **Mémoire du processus** : au premier appel, (pic de mémoire résidente après l'appel) − (mémoire résidente juste avant). `resource` sous Linux et macOS, `psutil` sous Windows (où `resource` n'existe pas).
2. **Vérification** du résultat avec `ccl/verifier.py`. Un résultat faux arrête le benchmark.
3. **Temps** : `time.perf_counter`, 5 répétitions sur chacune des 3 graines (0, 1, 2), soit 15 mesures par cas ; voir ci-dessous. Seul l'appel est chronométré : la validation de l'image et la vérification sont en dehors.
4. **`tracemalloc`** : pic des allocations pendant un appel séparé, car il ralentit l'exécution.

Les algorithmes dont la signature diffère (DFS, propagation) passent par un adaptateur qui ne fait que transmettre l'appel, sans toucher à l'image.

## Statistiques de temps

Pour chaque cas, le csv contient la **moyenne**, la **médiane** et l'**écart-type** (échantillon, n − 1) de toutes les mesures, ainsi que leur nombre (`nb_mesures`) et les graines mesurées (`graines`). L'écart-type est vide s'il n'y a qu'une mesure.

- Les mesures alternent les graines (répétition 1 : graines 0, 1, 2 ; puis répétition 2, etc.). Un cas interrompu par le délai garde les statistiques des mesures déjà faites, avec `nb_mesures` plus petit et la cause dans `detail`.
- Pour les images aléatoires et les rectangles, l'écart-type mêle le bruit de mesure et la différence entre les images. Pour les images déterministes (damier, points isolés, bloc plein, serpentin), toutes les graines donnent la même image : il ne mesure que le bruit.
- La mémoire est mesurée sur la première graine seulement ; chaque graine est vérifiée. La colonne `densite` est la moyenne sur les graines.
- Les graphes de temps tracent la médiane avec une barre d'erreur d'un écart-type. En échelle logarithmique, la barre basse est limitée à 90 % de la valeur.

## DFS récursif et grandes images

La profondeur de récursion peut approcher le nombre de pixels (1 000 000 en 1000 × 1000). Les mesures tournent donc dans un thread créé après `threading.stack_size` (512 Mio, sinon la plus grande taille acceptée), avec `sys.setrecursionlimit(H·W + 1000)`. Le même dispositif est utilisé pour tous les algorithmes.

Si le cas échoue malgré tout, il est noté `echec` dans le csv et le benchmark continue : `RecursionError`, `MemoryError`, plantage du processus (un débordement de pile ne se rattrape pas en Python, d'où le processus séparé) ou délai dépassé (`--delai`, 600 s par cas). La colonne `detail` donne la cause et l'étape.

## Environnement de mesure

Chaque lancement écrit `environnement.json` à côté de `resultats.csv` : date, CPU, architecture, cœurs physiques et logiques, RAM totale (Gio), système d'exploitation, version et implémentation de Python, ainsi que les réglages du benchmark (tailles, algorithmes, répétitions, graines, délai, `tracemalloc`). Le nom de la machine et celui de l'utilisateur ne sont pas relevés.

```
python -m benchmark.environnement      # affiche la description sans lancer le benchmark
```

Les temps ne se comparent qu'entre mesures faites dans le même environnement. Publier ce fichier avec le csv.

## Colonnes du csv

`algorithme, connexite, H, W, densite, image, statut, detail, temps_moyen_s, temps_median_s, temps_ecart_type_s, nb_mesures, graines, memoire_tracemalloc_ko, memoire_processus_ko`

`statut` vaut `ok`, `echec`, `erreur` ou `faux`. Un cas `ok` peut avoir un `detail` : des temps sont mesurés, mais le délai a interrompu la série de mesures ou la mesure `tracemalloc`.

## Limites des mesures de mémoire

### `tracemalloc` sous-estime le DFS récursif

`tracemalloc` ne compte que les blocs demandés aux allocateurs de mémoire de Python. **La pile d'appels n'en fait pas partie** : ni la pile C du thread, ni, depuis CPython 3.11, la pile des cadres d'exécution Python, réservée directement auprès du système. Depuis CPython 3.12, un appel d'une fonction Python à une autre ne consomme en principe plus de pile C : l'essentiel de ce qui manque est alors la pile des cadres.

Exemple observé sur une image pleine 200 × 200 (Python 3.13, Windows) : `tracemalloc` indiquait 2196 Ko pour le DFS récursif contre 1473 Ko pour l'itératif, un écart faible pour une récursion de plusieurs dizaines de milliers d'appels.

Pour la mémoire du DFS récursif, il faut donc regarder `memoire_processus_ko`, qui inclut les piles.

Quand la récursion est très profonde, la mesure `tracemalloc` peut aussi devenir extrêmement lente (probablement parce que `tracemalloc` parcourt la pile à chaque allocation). Elle passe en dernier pour ne pas faire perdre les autres mesures ; `--sans-tracemalloc` la désactive.

### La mémoire du processus est bruitée

- Elle est comptée par pages et dépend de l'allocateur : elle peut valoir 0 si l'algorithme réutilise de la mémoire déjà réservée, et un pic antérieur à l'appel (imports, création de l'image) peut fausser la différence.
- Elle n'est significative que sur les **grandes images**. Sur les petites, utiliser `tracemalloc`.
- Une valeur nulle n'apparaît pas sur les graphes (échelle logarithmique).
- Les deux mesures ne comptent pas la même chose : ne pas les mélanger dans une même comparaison.

## Profilage ligne par ligne

Le benchmark compare les algorithmes ; `benchmark/profilage.py` montre **quelles lignes** coûtent le temps et la mémoire. Il utilise `line_profiler` et `memory_profiler`, installés par `pip install -r requirements.txt`.

```
python -m benchmark.profilage                                        # tous les algorithmes principaux
python -m benchmark.profilage --algos union_find --outil temps       # un algorithme, temps seulement
python -m benchmark.profilage --image serpentin --connexite 8 --taille 300
```

| Option | Défaut | Rôle |
|---|---|---|
| `--algos` | tous | `dfs_iteratif`, `dfs_aplati`, `dfs_marquage`, `union_find_naif`, `union_find`, `propagation` |
| `--outil` | `tout` | `temps`, `memoire` ou `tout` |
| `--image` | `aleatoire_0.5` | une image du jeu standard |
| `--connexite` | 4 | 4 ou 8 |
| `--taille` | 200 | côté de l'image pour le profil de temps |
| `--taille-memoire` | 100 | côté de l'image pour le profil de mémoire |
| `--sorties` | `benchmark/results/` | dossier des rapports |

Les rapports sont affichés et écrits dans `profilage_temps_<algo>.txt` et `profilage_memoire_<algo>.txt`.

- **Temps** (`line_profiler`) : colonnes `Hits` (nombre d'exécutions de la ligne), `Time` (en microsecondes) et `% Time`. Pour l'Union-Find, la passe principale, `join` et `find` sont profilés.
- **Mémoire** (`memory_profiler`) : `Mem usage` (mémoire du processus après la ligne) et `Increment`, pour la fonction principale seulement.
- Le profilage ralentit beaucoup l'exécution : ses durées ne sont pas comparables à celles du benchmark. Utiliser les pourcentages pour comparer les lignes d'une même fonction.
- `memory_profiler` mesure la mémoire du processus à chaque ligne : il est très lent, et sur de petites images les incréments restent souvent à 0 (voir les limites de la mémoire du processus ci-dessus). Augmenter `--taille-memoire` prend vite plusieurs minutes, surtout avec `propagation`. `memory_profiler` n'est plus activement maintenu.
- `dfs_recursif` n'est pas profilé : sa fonction récursive est locale et dépasserait la limite de récursion sans la grande pile du benchmark.

## Sorties

Dans `benchmark/results/` : `resultats.csv`, `environnement.json`, et pour chaque mesure et chaque connexité un graphe (`temps_c4.png`, `memoire_tracemalloc_c8.png`, `memoire_processus_c4.png`, ...). Une croix signale un cas sans résultat.

`comparaison_c4_c8.png` montre le ratio des temps médians 8/4-connexité à la plus grande taille du csv, légende sous le graphe. Les algorithmes absents ou incomplets à cette taille sont listés sous le titre et affichés par `benchmark.plots` : `propagation` est limité à 200, et `dfs_recursif` peut échouer à 1000.

Ces fichiers sont ignorés par git ; pour publier les résultats finaux : `git add -f`, par une seule personne.
