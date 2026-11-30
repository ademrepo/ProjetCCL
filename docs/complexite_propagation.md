# Complexité de la propagation de labels (méthode naïve)

Code : `ccl/label_propagation.py`. Notations : image de H × W pixels, N = H·W.

## Principe

1. Chaque pixel objet reçoit un numéro différent.
2. On balaie l'image en avant puis en arrière : chaque pixel prend le plus petit numéro parmi le sien et ceux de ses voisins. On recommence tant qu'un numéro a changé.
3. On renumérote les composantes 1..k dans l'ordre de lecture (désactivable avec `renumeroter=False`).

## Temps

- Étapes 1 et 3 : O(N).
- Un tour (aller et retour) : 2N pixels visités, avec au plus 8 voisins chacun, donc O(N).
- Total : O(N·T), où T est le nombre de tours. Il y a toujours au moins un dernier tour qui ne change rien et sert à détecter la stabilité.

T dépend de la **forme** des composantes. Un balayage propage un numéro sur toute une portion de chemin orientée dans son sens, mais d'un seul pas là où le chemin va à contresens. Une composante simple (bloc plein) se stabilise en quelques tours. Une composante sinueuse (serpentin, labyrinthe) demande un nombre de tours qui croît avec le nombre de virages. À chaque tour avant la stabilité, le numéro minimal d'une composante avance d'au moins un pixel sur le plus court chemin vers les pixels qui ne l'ont pas encore, donc T ≤ N + 1 : le temps est borné par **O(N²)**.

## Mémoire

La matrice des labels L, les deux listes d'ordre de parcours `aller` et `retour` (N couples) et la table de renumérotation : **O(N)**. La constante est plus grande que celle du DFS à cause des deux listes.

## Comparaison

| Algorithme | Temps | Mémoire en plus de l'image |
|---|---|---|
| DFS (itératif, récursif) | O(N) | O(N) |
| Union-Find optimisé | O(N·α(N)) | O(N) |
| Propagation naïve | O(N·T), au pire O(N²) | O(N) |

Le benchmark limite la propagation aux images de 200 × 200 (`TAILLE_MAX`).
