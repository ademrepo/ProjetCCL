# Benchmark : méthode et limites

```
python -m benchmark.run_benchmarks --rapide     # essai : tailles 20 et 50
python -m benchmark.run_benchmarks              # tailles 50, 100, 200, 500, 1000
python -m benchmark.plots                       # refait les graphes à partir du csv
```

Options : `--tailles`, `--algos`, `--repetitions`, `--delai`, `--sans-tracemalloc`, `--sans-graphes`, `--sorties`.

## Ce qui est mesuré

Chaque algorithme de `ALGORITHMS`, en 4 et 8-connexité, sur les 10 images du jeu standard (5 densités aléatoires, damier, points isolés, bloc plein, serpentin, rectangles).

Chaque cas tourne dans un **processus séparé**, dans cet ordre :

1. **Mémoire du processus** : au premier appel, (pic de mémoire résidente après l'appel) − (mémoire résidente juste avant). `resource` sous Linux et macOS, `psutil` sous Windows (où `resource` n'existe pas).
2. **Vérification** du résultat avec `ccl/verifier.py`. Un résultat faux arrête le benchmark.
3. **Temps** : `time.perf_counter`, meilleur de 3 répétitions. Seul l'appel est chronométré : la validation de l'image et la vérification sont en dehors.
4. **`tracemalloc`** : pic des allocations pendant un appel séparé, car il ralentit l'exécution.

Les algorithmes dont la signature diffère (DFS, propagation) passent par un adaptateur qui ne fait que transmettre l'appel, sans toucher à l'image.

## DFS récursif et grandes images

La profondeur de récursion peut approcher le nombre de pixels (1 000 000 en 1000 × 1000). Les mesures tournent donc dans un thread créé après `threading.stack_size` (512 Mio, sinon la plus grande taille acceptée), avec `sys.setrecursionlimit(H·W + 1000)`. Le même dispositif est utilisé pour tous les algorithmes.

Si le cas échoue malgré tout, il est noté `echec` dans le csv et le benchmark continue : `RecursionError`, `MemoryError`, plantage du processus (un débordement de pile ne se rattrape pas en Python, d'où le processus séparé) ou délai dépassé (`--delai`, 180 s par cas). La colonne `detail` donne la cause et l'étape.

## Colonnes du csv

`algorithme, connexite, H, W, densite, image, statut, detail, temps_s, memoire_tracemalloc_ko, memoire_processus_ko`

`statut` vaut `ok`, `echec`, `erreur` ou `faux`. Un cas `ok` peut avoir un `detail` : le temps est mesuré, mais la mesure `tracemalloc` a été interrompue.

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

## Sorties

Dans `benchmark/results/` : `resultats.csv`, et pour chaque mesure et chaque connexité un graphe (`temps_c4.png`, `memoire_tracemalloc_c8.png`, `memoire_processus_c4.png`, ...). Une croix signale un cas sans résultat. Ces fichiers sont ignorés par git ; pour publier les résultats finaux : `git add -f`, par une seule personne.
