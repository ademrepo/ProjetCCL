# Complexité de l'Union-Find

Notations : l'image a **n lignes et m colonnes**, soit **N = n·m pixels**. La première passe crée des labels provisoires (au plus N) et la structure Union-Find travaille sur ces labels. Dans la suite, « k éléments » désigne le nombre d'éléments de la structure.

La structure stocke une forêt : chaque élément pointe vers un parent (`parent[x]`) et la racine d'un arbre représente l'ensemble. Le coût de `find` est donc la **hauteur** de l'arbre parcouru, et `union` coûte deux `find` plus une affectation O(1).

## 1. Version naïve : O(k) par opération

`find` remonte simplement jusqu'à la racine, et `union` accroche une racine sous l'autre sans réfléchir.

Dans le pire cas, les unions successives forment une **chaîne** : 1 ← 2 ← 3 ← … ← k. Un `find` sur le dernier élément parcourt alors les k nœuds, donc **O(k) par opération**. Sur une image, l'étiquetage complet peut alors coûter jusqu'à **O(N²)** en théorie.

## 2. Union par rang seule : O(log k) par opération

On accroche toujours l'arbre de plus petit rang sous celui de plus grand rang (le rang majore la hauteur). Le rang n'augmente que si l'on unit deux arbres de même rang r, et le nouvel arbre (rang r + 1) contient alors au moins deux arbres de rang r.

Par récurrence, **un arbre de rang r contient au moins 2^r éléments**. Comme il y a au plus k éléments, on a 2^r ≤ k, donc r ≤ log₂ k. La hauteur de tout arbre est donc au plus log₂ k, et **`find` comme `union` coûtent O(log k) dans le pire cas**.

(L'union par taille, qui accroche le plus petit ensemble sous le plus grand, donne exactement la même borne.)

## 3. Compression de chemin seule : O(log k) amorti

Pendant un `find`, une fois la racine trouvée, on fait pointer **directement vers la racine** tous les nœuds rencontrés. Un `find` isolé peut encore coûter cher (O(k) sur une longue chaîne), mais il aplatit le chemin et les appels suivants deviennent presque gratuits.

Le résultat (Tarjan et van Leeuwen) est que, sur une suite de nombreuses opérations, le coût **amorti** est **O(log k) par opération**. « Amorti » signifie que c'est le coût moyen sur toute la suite d'opérations, garanti même dans le pire cas, et non un coût valable pour chaque appel pris isolément.

## 4. Les deux ensemble : O(α(k)) amorti

En combinant l'union par rang et la compression de chemin, Tarjan a montré qu'une suite de M opérations sur k éléments coûte **O(M·α(k))**, soit **O(α(k)) amorti par opération**.

α est l'**inverse de la fonction d'Ackermann**. Elle croît si lentement que **α(k) ≤ 4 pour tout k < 2^65536**, un nombre bien plus grand que le nombre d'atomes de l'univers. En pratique, chaque opération coûte donc un temps **quasi constant**.

Pour l'étiquetage, chaque pixel déclenche au plus 4 unions (en 8-connexité) et un `find` en seconde passe. Le coût total est donc **O(N·α(N))**, c'est-à-dire pratiquement **linéaire en le nombre de pixels**, comme le DFS.

### Récapitulatif

| Version | Coût de `find` / `union` | Étiquetage d'une image de N pixels |
|---|---|---|
| Naïve | O(k) pire cas | jusqu'à O(N²) |
| Union par rang seule | O(log k) pire cas | O(N log N) |
| Compression seule | O(log k) amorti | O(N log N) |
| Rang + compression | O(α(k)) amorti | O(N·α(N)), quasi linéaire |

### Remarque d'implémentation

Notre `find` est **itératif en deux passes** : une première boucle remonte jusqu'à la racine, puis une seconde repasse sur le chemin et fait pointer chaque nœud vers la racine. Une version récursive serait plus courte, mais sur une grande image une chaîne peut compter des dizaines de milliers de nœuds, ce qui dépasse la limite de récursion de Python (environ 1000 appels) et provoque une `RecursionError`. La version itérative n'a pas ce problème et utilise une mémoire supplémentaire O(1). De plus, `union` renvoie `False` quand les deux racines sont déjà égales et `True` quand une fusion a eu lieu, ce qui permet de compter les composantes : **nombre de composantes = labels créés − unions réussies**.

## 5. Mémoire : Union-Find ligne par ligne contre DFS

**DFS (récursif ou itératif).** Il faut un tableau `visité` (ou le tableau des labels) de taille n·m. En plus, la pile du DFS peut contenir, dans le pire cas (une composante en serpentin qui couvre toute l'image), de l'ordre de n·m pixels. La mémoire est donc **O(n·m)**. Pour le DFS récursif, cette profondeur devient une profondeur de récursion, ce qui provoque une `RecursionError` en Python bien avant d'atteindre la limite de mémoire.

**Union-Find ligne par ligne.** Pour décider des fusions, le pixel (i, j) n'a besoin que de la **ligne courante et de la ligne précédente** (voisins gauche, haut, et diagonales du haut en 8-connexité). On peut donc parcourir l'image ligne par ligne en ne gardant que :

- les labels de la ligne précédente et de la ligne courante (2·m cases) ;
- une structure Union-Find sur les labels encore « vivants ». Après chaque ligne, on renumérote les labels de la ligne qui vient d'être traitée de 1 à p, avec p ≤ m/2 + 1, et on repart d'une petite structure. Elle reste donc de taille O(m).

La mémoire supplémentaire est alors **O(m)**. En choisissant de parcourir l'image dans le sens de sa plus petite dimension (par colonnes si l'image est plus large que haute, ce qui est valable car la 4- et la 8-connexité sont symétriques), on obtient **O(min(n, m))**, contre **O(n·m)** pour le DFS. Le temps reste O(N·α(N)).

C'est la fonction `compter_composantes_ligne_par_ligne` de `ccl/union_find.py`, un **bonus hors énoncé**. Elle renvoie le nombre de composantes sans construire la matrice des labels. Attention : `ccl_union_find`, qui renvoie la matrice complète des labels, occupe forcément O(n·m), puisque son résultat a cette taille. La comparaison mémoire n'a de sens que pour le comptage, ou si les labels de chaque ligne sont écrits au fur et à mesure (dans un fichier par exemple) au lieu d'être tous gardés en mémoire. Cette fonction n'est pas dans `ALGORITHMS` (elle ne renvoie pas de labels) : le benchmark ne la mesure donc pas.
