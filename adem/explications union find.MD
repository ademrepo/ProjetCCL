# Fiche de synthèse : CCL avec Union-Find

Cette fiche explique la solution de `union_find.py`, puis répond aux questions qu'on peut se poser (ou nous poser) sur ce code.

**Sommaire**
1. [Le problème](#1-le-problème)
2. [L'idée de la solution](#2-lidée-de-la-solution)
3. [Les outils du CCL](#3-les-outils-du-ccl)
4. [Exemple pas à pas](#4-exemple-pas-à-pas)
5. [Les fonctions](#5-les-fonctions)
6. [`ccl_deux_passes` bloc par bloc](#6-ccl_deux_passes-bloc-par-bloc)
7. [`rang` en détail](#7-rang-en-détail)
8. [`nouveau_label` en détail](#8-nouveau_label-en-détail)
9. [Pourquoi la version optimisée est meilleure](#9-pourquoi-la-version-optimisée-est-meilleure)
10. [Le comptage ligne par ligne](#10-le-comptage-ligne-par-ligne)
11. [La syntaxe Python utilisée](#11-la-syntaxe-python-utilisée)
12. [Questions et réponses](#12-questions-et-réponses)
13. [Résumé en une minute](#13-résumé-en-une-minute)

---

## 1. Le problème

On a une image binaire : `0` = fond, `1` = objet. CCL (*Connected Component Labeling*, étiquetage des composantes connexes) veut dire : **donner le même numéro à tous les pixels d'un même objet**.

```
Entrée          Sortie
1 0 1 0 1       1 0 1 0 2
1 1 1 0 1       1 1 1 0 2        → 2 objets
```

La **connexité** définit quels pixels se touchent :
- **4** : par un côté ;
- **8** : par un côté ou par une diagonale.

```
0 1        4-connexité : 2 objets
1 0        8-connexité : 1 objet
```

---

## 2. L'idée de la solution

L'ordinateur lit **une case à la fois**, de gauche à droite puis de haut en bas. Il ne sait pas encore ce qui vient après : deux morceaux qui semblent séparés peuvent se rejoindre plus bas.

La solution se fait donc en **deux passes** :

| Passe | Ce qu'elle fait | Opération |
|---|---|---|
| 1 | Donne des labels **provisoires** et note lesquels désignent le même objet | `join` |
| 2 | Remplace chaque label par le numéro final de son groupe | `find` |

L'**Union-Find** sert à gérer ces groupes de labels :
- chaque label est un nœud d'un arbre ;
- `parent[x]` indique à qui `x` est rattaché ;
- le **chef** (la racine) est rattaché à lui-même : `parent[x] == x` ;
- un arbre = un groupe de labels qui désignent le même objet.

> **À retenir :** l'Union-Find travaille sur les **labels**, pas sur les pixels.

### Les trois règles de la passe 1

On regarde seulement les voisins **déjà lus** :

| Voisins étiquetés | Action |
|---|---|
| Aucun | Créer un nouveau label |
| Un | Copier son label |
| Plusieurs | Copier le premier et appeler `join` entre lui et chacun des autres |

---

## 3. Les outils du CCL

### Les entrées

| Outil | Rôle |
|---|---|
| `image` | La grille de 0 et de 1. Elle n'est jamais modifiée |
| `connectivity` | 4 ou 8 (4 par défaut) |
| `optimise` | `True` : version optimisée (par défaut) ; `False` : version naïve |

### Les structures

| Outil | Contenu | Utilisation |
|---|---|---|
| `h`, `w` | Hauteur et largeur | Boucles et limites de l'image |
| `labels` | Grille de la taille de l'image, remplie de 0 | Passe 1 : labels provisoires. Passe 2 : labels finaux |
| `VOISINS_PRECEDENTS` | Dictionnaire des déplacements pour 4 et 8 | Dit où regarder |
| `decalages` | La liste choisie dans ce dictionnaire | Parcourue pour chaque pixel objet |
| `voisins` | Liste temporaire des **labels** voisins | Décide quelle règle appliquer |
| `parent` | `parent[l]` = parent du label `l` | Représente les groupes |
| `rang` | Borne maximale de la hauteur de l'arbre d'un chef | Choisit qui passe sous qui |
| `prochain_label` | Prochain numéro libre (commence à 1) | Création de labels |
| `nouveau_label` | Dictionnaire `chef → numéro final` | Numérote les objets 1, 2, 3... |

La case 0 de `parent` et de `rang` correspond au fond. Ainsi, le label 1 est à l'indice 1.

### `VOISINS_PRECEDENTS`

```python
VOISINS_PRECEDENTS = {
    4: [(0, -1), (-1, 0)],
    8: [(0, -1), (-1, -1), (-1, 0), (-1, 1)],
}
```

Chaque couple `(di, dj)` est un déplacement (ligne, colonne). `-1` en ligne = monter ; `-1` en colonne = aller à gauche.

| Déplacement | Voisin | Utilisé en |
|---|---|---|
| `(0, -1)` | gauche | 4 et 8 |
| `(-1, 0)` | haut | 4 et 8 |
| `(-1, -1)` | haut-gauche | 8 |
| `(-1, 1)` | haut-droite | 8 |

```
En 4 :    . H .          En 8 :    HG H HD
          G X .                    G  X  .
          . . .                    .  .  .
```

(`X` = le pixel actuel)

---

## 4. Exemple pas à pas

Une image en forme de **U**, en 4-connexité : c'est **un seul objet**.

```
1 0 1
1 0 1
1 1 1
```

### Passe 1

Les positions sont notées `(ligne, colonne)`, à partir de 0.

| Pixel | `voisins` | Label écrit | `parent` | `rang` | `prochain_label` après |
|---|---|---|---|---|---|
| départ | | | `[0]` | `[0]` | 1 |
| (0,0) | `[]` | 1 (nouveau) | `[0,1]` | `[0,0]` | 2 |
| (0,2) | `[]` | 2 (nouveau) | `[0,1,2]` | `[0,0,0]` | 3 |
| (1,0) | `[1]` | 1 | `[0,1,2]` | `[0,0,0]` | 3 |
| (1,2) | `[2]` | 2 | `[0,1,2]` | `[0,0,0]` | 3 |
| (2,0) | `[1]` | 1 | `[0,1,2]` | `[0,0,0]` | 3 |
| (2,1) | `[1]` | 1 | `[0,1,2]` | `[0,0,0]` | 3 |
| (2,2) | `[1,2]` | 1, puis `join(1,2)` | **`[0,1,1]`** | **`[0,1,0]`** | 3 |

À la dernière case, le label **1** est à gauche et le label **2** en haut : on découvre qu'ils désignent le même objet.

`join` modifie `parent`, **pas la grille**. Il reste donc des 2 :

```
1 0 2
1 0 2
1 1 1
```

### Passe 2

- `find(1)` → 1
- `find(2)` → `parent[2] = 1` → 1

```
Avant          Après
1 0 2          1 0 1
1 0 2    →     1 0 1
1 1 1          1 1 1
```

`nouveau_label = {1: 1}` contient une entrée : **1 objet**.

---

## 5. Les fonctions

| Fonction | Paramètres | Rôle |
|---|---|---|
| `find_naif(parent, x)` | tableau + 1 label | Trouve le chef de `x` |
| `join_naif(parent, a, b)` | tableau + 2 labels | Réunit les groupes de `a` et `b` |
| `find_optimise(parent, x)` | tableau + 1 label | Trouve le chef et raccourcit le chemin |
| `join_optimise(parent, rang, a, b)` | 2 tableaux + 2 labels | Réunit selon le rang |
| `ccl_deux_passes(image, connectivity, optimise)` | | L'algorithme complet |
| `ccl_union_find_naif(image, connectivity)` | | Lance l'algorithme avec `optimise=False` |
| `ccl_union_find(image, connectivity)` | | Lance l'algorithme avec `optimise=True` |

Les deux fonctions CCL renvoient `(labels, nombre)`. Les deux versions partagent le même parcours : seules les fonctions `find` et `join` changent, ce qui permet de les comparer équitablement.

### `find_naif`

```python
while parent[x] != x:
    x = parent[x]
return x
```

On monte de parent en parent jusqu'au chef, sans rien modifier.

### `join_naif`

1. Chercher le chef de `a` (`ra`) et celui de `b` (`rb`).
2. Même chef : déjà le même groupe, renvoyer `False`.
3. Sinon, `parent[rb] = ra` et renvoyer `True`.

On relie les **chefs**, et non `a` et `b` directement, pour ne pas détacher un label du reste de son arbre.

### `find_optimise` : la compression de chemin

**Première boucle :** trouver le chef (`racine`).

**Deuxième boucle :** repartir de `x` et rattacher chaque label du chemin directement au chef.

```python
while parent[x] != racine:
    suivant = parent[x]     # 1. retenir la prochaine étape
    parent[x] = racine      # 2. rattacher x au chef
    x = suivant             # 3. avancer
```

`suivant` est nécessaire : sans lui, on perdrait la suite du chemin en écrasant `parent[x]`.

Exemple avec `parent = [0,1,1,2,3]` et `find_optimise(parent, 4)` :

| Tour | `x` | Modification | `parent` après |
|---|---|---|---|
| 1 | 4 | `parent[4] = 1` | `[0,1,1,2,1]` |
| 2 | 3 | `parent[3] = 1` | `[0,1,1,1,1]` |
| fin | 2 | rien, déjà rattaché au chef | inchangé |

```
Avant :   1              Après :       1
          |                          / | \
          2                         2  3  4
          |
          3
          |
          4
```

Le groupe reste le même ; seuls les chemins changent.

### `join_optimise` : l'union par rang

Elle trouve les deux chefs avec `find_optimise`. S'ils sont identiques, elle renvoie `False`. Sinon :

| Cas | Action | Rang |
|---|---|---|
| `rang[ra] < rang[rb]` | `ra` passe sous `rb` | inchangé |
| `rang[ra] > rang[rb]` | `rb` passe sous `ra` | inchangé |
| rangs égaux | `rb` passe sous `ra` | `rang[ra]` augmente de 1 |

Puis elle renvoie `True`.

---

## 6. `ccl_deux_passes` bloc par bloc

### Vérification

```python
if connectivity not in VOISINS_PRECEDENTS:
    raise ValueError("connectivity doit valoir 4 ou 8")
```

Si la valeur n'est pas une clé du dictionnaire (4 ou 8), `raise` déclenche une erreur et la fonction s'arrête.

### Préparation

- `h = len(image)` : nombre de lignes.
- `w` : longueur de la première ligne, ou 0 si l'image n'a pas de ligne.
- La boucle de création de `labels` ajoute `h` lignes de `w` zéros.
- `decalages` : les voisins à regarder.
- `parent = [0]`, `rang = [0]`, `prochain_label = 1`.

La fonction suppose que toutes les lignes ont la même longueur.

### Passe 1

1. Deux boucles `i` (lignes) et `j` (colonnes) parcourent l'image.
2. Pixel de fond : `continue` passe au pixel suivant.
3. `voisins = []` : nouvelle liste pour ce pixel.
4. Pour chaque déplacement, on calcule la position du voisin : `ni = i + di`, `nj = j + dj`.
5. On vérifie qu'il est dans l'image, **puis** qu'il a un label.
6. On ajoute son **label** (pas sa position) à `voisins`.
7. Liste vide : on crée un label.

```python
labels[i][j] = prochain_label     # le pixel reçoit le numéro
parent.append(prochain_label)     # le label est son propre chef
rang.append(0)                    # son rang commence à 0
prochain_label += 1               # on prépare le suivant
```

8. Sinon, le pixel copie `voisins[0]`, et on appelle `join` entre `voisins[0]` et chaque `voisins[k]`, à partir de `k = 1`. Avec un seul voisin, la boucle ne fait aucun tour.

### Zoom : `voisins`, `voisins[0]` et la boucle des `join`

```python
labels[i][j] = voisins[0]
for k in range(1, len(voisins)):
    autre = voisins[k]
    if optimise:
        join_optimise(parent, rang, voisins[0], autre)
    else:
        join_naif(parent, voisins[0], autre)
```

#### `voisins[0]` n'est **pas** la case actuelle

C'est le **label du premier voisin étiqueté trouvé**. La case actuelle n'est jamais dans la liste : elle n'a pas encore de label quand on la construit. La première ligne ci-dessus lui **donne** la valeur de `voisins[0]`.

Dans l'image de la démonstration, au pixel `(1,4)` en 4-connexité :

```
              j=3   j=4
      i=0      .     2     ← voisin du haut : label 2
      i=1      3     X     ← voisin de gauche : label 3 ; X = case actuelle
```

| Étape | Résultat |
|---|---|
| Construire la liste (gauche, puis haut) | `voisins = [3, 2]` |
| `labels[1][4] = voisins[0]` | la case actuelle reçoit **3** |
| `k = 1` : `join(3, 2)` | `parent[2] = 3` : un seul groupe |

#### `voisins[0]` n'est pas toujours le voisin de gauche

La liste suit l'ordre de `decalages` et ne garde que les voisins étiquetés. En 4-connexité :

| Gauche | Haut | `voisins` | `voisins[0]` vient de | Appels à `join` |
|---|---|---|---|---|
| 3 | 2 | `[3, 2]` | la gauche | 1 |
| 3 | fond | `[3]` | la gauche | 0 |
| fond | 2 | `[2]` | le haut | 0 |
| fond | fond | `[]` | n'existe pas : nouveau label | 0 |

(« fond » signifie ici aussi « hors de l'image ».)

#### Pourquoi `k` commence-t-il à 1 ?

L'indice 0 est la référence : la fusionner avec elle-même ne servirait à rien. On ne saute **aucun voisin** : `voisins[0]` participe à chaque appel.

#### Pourquoi comparer seulement avec `voisins[0]` ?

Avec `[5, 2, 7]`, on appelle `join(5,2)`, puis `join(5,7)`. Les labels 2 et 7 sont alors dans le même groupe sans appeler `join(2,7)`. Pour `n` éléments, `n - 1` appels suffisent.

`voisins[0]` est une référence pratique, pas forcément le **chef** : `join` cherche lui-même les chefs avec `find`.

#### Et si les labels sont identiques ?

La liste peut contenir des doublons, comme `[1, 1]`. `join(1,1)` trouve le même chef des deux côtés, renvoie `False` et ne réunit rien. Cela arrive aussi avec des labels différents **déjà réunis**.

#### Ne pas confondre

| Écriture | Ce que c'est |
|---|---|
| `(i, j)` | La **position** de la case actuelle |
| `(ni, nj)` | La **position** d'un voisin |
| `image[i][j]` | Le pixel d'entrée : 0 ou 1 |
| `labels[i][j]` | Le **label** de la case |
| `voisins[k]` | Le label rangé à l'indice `k` de la liste ; `k` n'est pas une position dans l'image |
| `parent[2] = 3` | « Le label 2 est rattaché au label 3 » ; la case de l'image en ligne ou colonne 2 n'est pas concernée |

### Passe 2

1. `nouveau_label = {}` : dictionnaire vide.
2. On reparcourt la grille dans le même ordre, en ignorant le fond.
3. `l` (la lettre L minuscule) est le label provisoire.
4. `find` donne son chef, `racine`.
5. Chef jamais vu : on lui donne le numéro `len(nouveau_label) + 1`.
6. On écrit `nouveau_label[racine]` dans la grille, que le chef soit nouveau ou déjà connu.

### Retour

```python
return labels, len(nouveau_label)
```

La grille étiquetée et le nombre d'objets.

---

## 7. `rang` en détail

### À quoi sert-il ?

Quand on réunit deux groupes, un chef doit passer sous l'autre. `rang` sert à choisir lequel, pour **éviter de faire grandir les arbres inutilement**.

On peut le lire comme « le nombre d'étages sous ce chef, **au maximum** » (la compression peut raccourcir un arbre sans changer son rang).

```
Groupe 1 (rang 2)      Groupe 5 (rang 0)

     1                        5
    / \
   2   3
       |
       4
```

| Mettre 5 sous 1 (avec rang) | Mettre 1 sous 5 (sans critère) |
|---|---|
| l'arbre garde 2 étages | l'arbre passe à 3 étages |

`rang` **ne change pas le résultat** : il agit seulement sur la forme des arbres, donc sur la vitesse. Ce n'est ni un label, ni un nombre de pixels.

### Peut-il dépasser 1 ?

Oui. Il augmente seulement quand on réunit deux chefs de **même rang** :

```
rang 0 + rang 0  →  rang 1
rang 1 + rang 1  →  rang 2
rang 2 + rang 2  →  rang 3
rang 2 + rang 0  →  rang 2
```

Image où il atteint 2 (4-connexité) :

```
1 0 1 0 1 0 1
1 1 1 0 1 1 1
0 0 1 1 1 0 0
```

| Moment | Fusions | `parent` | `rang` |
|---|---|---|---|
| Fin de la ligne 0 | aucune, 4 labels créés | `[0,1,2,3,4]` | `[0,0,0,0,0]` |
| Fin de la ligne 1 | `join(1,2)`, `join(3,4)` | `[0,1,1,3,3]` | `[0,1,0,1,0]` |
| Ligne 2 | `join(1,3)` | `[0,1,1,1,3]` | `[0,2,0,1,0]` |

### « Les pixels d'un même objet n'ont-ils pas le même label ? »

**Pas pendant la passe 1.** Ils peuvent avoir plusieurs labels différents ; ils ne sont uniformisés qu'à la passe 2. Si 1 000 pixels copient le label 1, il n'y a qu'un label et son rang reste 0. Le rang grandit quand **des labels différents** sont réunis.

### Pourquoi reste-t-il petit ?

Un groupe dont le chef a un rang `r` contient au moins `2^r` labels.

| Rang | Nombre minimal de labels |
|---|---|
| 0 | 1 |
| 1 | 2 |
| 2 | 4 |
| 3 | 8 |
| 10 | 1 024 |
| 20 | 1 048 576 |

Avec un million de labels, le rang ne peut pas dépasser 19.

---

## 8. `nouveau_label` en détail

Après les fusions, les numéros des chefs peuvent avoir des **trous**.

```
Image            Après la passe 1       Résultat
1 0 1 0 1        1 0 2 0 3              1 0 1 0 2
1 1 1 0 1        1 1 1 0 3              1 1 1 0 2
```

Ici `parent = [0,1,1,3]` : les chefs sont **1 et 3**, mais on veut les numéros **1 et 2**.

| Pixel lu | Label | Chef | Déjà connu ? | `nouveau_label` après | Écrit |
|---|---|---|---|---|---|
| (0,0) | 1 | 1 | non | `{1: 1}` | 1 |
| (0,2) | 2 | 1 | oui | `{1: 1}` | 1 |
| (0,4) | 3 | 3 | non | `{1: 1, 3: 2}` | 2 |
| les suivants | 1 ou 3 | 1 ou 3 | oui | inchangé | 1 ou 2 |

La taille finale du dictionnaire est le **nombre d'objets**. Les numéros suivent l'ordre dans lequel on rencontre les objets.

---

## 9. Pourquoi la version optimisée est meilleure

### Les deux faiblesses de la version naïve

| Faiblesse | Solution | Quand agit-elle ? |
|---|---|---|
| `join` peut créer de longues chaînes | union par rang | pendant la fusion |
| `find` reparcourt les mêmes longs chemins | compression de chemin | pendant la recherche |

### Un cas défavorable à la version naïve

On exécute `join(2,1)`, puis `join(3,1)`, `join(4,1)`...

```
Naïve : l'ancien groupe passe sous le nouveau label

      2          3          4
      |          |          |
      1          2          3
                 |          |
                 1          2
                            |
                            1

Optimisée : les nouveaux labels passent sous 2

         2
     / / | \ \
    1 3  4  5 ...
```

Pour 1 000 labels, les `find(1)` successifs demandent en naïf `0 + 1 + ... + 998`, soit environ **500 000 pas**. Avec l'union par rang, chaque `find(1)` demande au plus **un pas**.

### Complexité

| Version | Coût d'un `find` |
|---|---|
| Naïve | jusqu'à O(n) dans le pire cas |
| Union par rang seule | O(log n) au maximum |
| Rang + compression | O(α(n)) en **amorti** |

- `n` est le nombre de labels.
- **Amorti** : coût moyen sur toute une suite d'opérations. Un appel peut être long, mais il facilite les suivants.
- **α** est l'inverse de la fonction d'Ackermann. Elle ne dépasse pas 4 pour les tailles rencontrées en pratique : c'est presque constant.

Pour le CCL complet, avec `N = h × w` pixels :

| Version | Temps | Mémoire |
|---|---|---|
| Optimisée | O(N·α(N)), presque linéaire | O(N) |
| Naïve | O(N·L) au pire, avec L le nombre de labels (donc au plus O(N²)) | O(N) |

### Mesures

Une seule exécution par cas, images de N × N, 4-connexité, mesurées **avant la simplification de l'écriture du code**. Les temps dépendent de la machine.

| Image | N | Naïf | Optimisé |
|---|---|---|---|
| Aléatoire (environ 60 % de 1) | 200 | 0,126 s | 0,020 s |
| Aléatoire | 400 | 2,703 s | 0,076 s |
| Aléatoire | 800 | **28,664 s** | **0,304 s** |
| Escalier (dents verticales avec raccords) | 800 | 1,665 s | 0,305 s |
| Peigne (dents reliées en bas) | 800 | 0,215 s | 0,215 s |

**Conclusion honnête :** la version optimisée n'est pas plus rapide sur **toutes** les images (voir le peigne). Son intérêt est d'éviter que le temps explose sur les images défavorables à la version naïve. Ces mesures combinent les deux optimisations : elles ne disent pas quelle part du gain vient de chacune.

---

## 10. Le comptage ligne par ligne

> **État actuel :** `compter_composantes_ligne_par_ligne` est **en commentaire** dans `union_find.py`, en attente d'une discussion en groupe. Elle n'est pas utilisable tant qu'elle n'est pas décommentée.

### Qu'est-ce que c'est ?

Une solution à part entière pour **compter** les objets, mais **pas un CCL complet** : elle ne dit pas à quel objet appartient chaque pixel. Elle n'a pas besoin du CCL pour fonctionner ; elle réutilise seulement `VOISINS_PRECEDENTS`, `find_optimise` et `join_optimise`.

| | `ccl_union_find` | Comptage ligne par ligne |
|---|---|---|
| Nombre d'objets | oui | oui |
| Grille étiquetée | oui | non |
| Mémoire en plus de l'image | O(h × w) | O(min(h, w)) |

### Le principe

Pour traiter une ligne, on a seulement besoin de la ligne courante et de celle du dessus. On ne garde donc pas toute la grille `labels`.

Le compteur `composantes` :
- nouveau label : **+1** ;
- fusion réussie (`join_optimise` renvoie `True`) : **−1** ;
- `join_optimise` renvoie `False` : rien ne change, pour ne pas compter deux fois la même fusion.

### Exemple sur le U

| Ligne | `precedente` | `courante` | `composantes` |
|---|---|---|---|
| 0 | `[0,0,0]` | `[1,0,2]` | 2 |
| 1 | `[1,0,2]` | `[1,0,2]` | 2 |
| 2 | `[1,0,2]` | `[1,1,1]` | **1** |

### Ses outils

| Outil | Rôle |
|---|---|
| `precedente`, `courante` | Labels de la ligne du dessus et de la ligne en cours |
| `composantes` | Le compteur |
| `compact` | Renumérote les chefs de la ligne en 1, 2, 3... |
| `decalages_haut` | Colonnes à regarder au-dessus : `[0]` en 4, `[-1, 0, 1]` en 8 |
| `par_colonnes` | `True` si l'on lit l'image colonne par colonne |
| `nb_lignes`, `largeur` | Dimensions du parcours |

### Le nettoyage après chaque ligne

Sans nettoyage, `parent` pourrait grossir avec la taille de l'image. Après chaque ligne :

1. on cherche le chef de chaque label de la ligne ;
2. on renumérote ces chefs 1, 2, 3... ;
3. on recrée `parent` et `rang` avec seulement ces groupes ;
4. la ligne courante devient `precedente`.

```
Avant :   [5, 0, 5, 0, 8]
Après :   [1, 0, 1, 0, 2]        parent = [0, 1, 2]
```

Les objets déjà terminés restent comptés dans `composantes`.

### Image très large

Si `w > h` (par exemple 3 lignes et 1 000 colonnes), la fonction lit **colonne par colonne**, pour garder des tableaux de 3 cases au lieu de 1 000. Le nombre d'objets reste le même.

---

## 11. La syntaxe Python utilisée

### `if __name__ == "__main__":`

`__name__` est créée automatiquement par Python.

| Utilisation du fichier | `__name__` | La démonstration s'exécute ? |
|---|---|---|
| `python union_find.py` | `"__main__"` | oui |
| `import union_find` ou `from union_find import ...` | `"union_find"` | non |

### La démonstration

| Écriture | Signification |
|---|---|
| `I = [[...], [...]]` | Liste de listes ; `I[ligne][colonne]`, à partir de 0 |
| `for c in (4, 8):` | `(4, 8)` est un **tuple** ; deux tours, `c = 4` puis `c = 8` |
| `L, k = ccl_union_find(I, c)` | **Déballage** : la grille va dans `L`, le nombre dans `k` |
| `print(f"{c}-connexite : {k} composantes")` | **f-string** : le contenu de `{ }` est remplacé par sa valeur |
| `for ligne in L:` | Affiche la grille ligne par ligne |

Sans le `f`, les accolades seraient affichées telles quelles.

Sur l'image de la démonstration, les connexités 4 et 8 donnent la même grille et **4 objets** : aucune diagonale n'y relie des groupes séparés.

### Les valeurs par défaut

```python
def ccl_deux_passes(image, connectivity=4, optimise=True):
```

`connectivity=4` est utilisé **seulement si on ne donne rien**. On peut toujours écrire `ccl_deux_passes(image, 8)`. Sans `=4`, le paramètre serait obligatoire. Le choix de 4 est une décision de conception, que Python n'impose pas.

### Autres écritures

| Écriture | Signification |
|---|---|
| `a if condition else b` | Un `if` / `else` sur une ligne : vaut `a` si la condition est vraie, sinon `b` |
| `[0] * w` | Une liste de `w` zéros |
| `liste.append(v)` | Ajoute `v` à la fin |
| `len(liste)` | Nombre d'éléments |
| `continue` | Passe au tour suivant de la boucle |
| `raise ValueError(...)` | Déclenche une erreur |
| `cle in dictionnaire` | Cherche parmi les **clés** |
| `range(1, n)` | Les entiers de 1 à `n - 1` |
| `x += 1` | Ajoute 1 à `x` |

---

## 12. Questions et réponses

### Sur le principe

**Pourquoi deux passes ?**
Pendant la première lecture, on ne sait pas encore quels morceaux vont se rejoindre. La passe 1 enregistre les équivalences ; la passe 2 les applique une fois qu'elles sont toutes connues.

**Pourquoi regarder seulement les voisins déjà lus ?**
Les autres n'ont pas encore de label. Chaque paire de pixels voisins est examinée une fois, au moment où l'on traite le second : aucun contact n'est oublié.

**Pourquoi ne pas remplacer tous les 2 par des 1 dès qu'on les découvre équivalents ?**
Il faudrait reparcourir la grille à chaque fusion. `join` se contente de modifier `parent`, et la grille est corrigée en une seule fois à la passe 2.

**Qu'est-ce qui change en 8-connexité ?**
On regarde deux voisins de plus : haut-gauche et haut-droite. Le reste de l'algorithme est identique.

**Peut-il y avoir plusieurs `join` pour un seul pixel ?**
Oui, en 8-connexité il peut y avoir jusqu'à 4 voisins dans la liste, donc jusqu'à 3 appels. Cependant, **au plus un** réunit réellement deux groupes : la gauche, le haut-gauche et le haut se touchent déjà entre eux, et si le haut est un objet, il touche aussi le haut-droite.

**`voisins[0]`, est-ce la case actuelle ?**
Non. C'est le label du premier voisin étiqueté trouvé. La case actuelle le **copie** (voir le [zoom de la section 6](#zoom--voisins-voisins0-et-la-boucle-des-join)).

**Pourquoi choisir `voisins[0]` et pas un autre ? Le plus petit label, par exemple ?**
N'importe quel élément de la liste conviendrait, puisqu'ils finissent tous dans le même groupe. `voisins[0]` existe toujours quand la liste n'est pas vide. Chercher le plus petit n'est pas nécessaire : la passe 2 choisit les numéros finaux.

**La case actuelle doit-elle aussi passer par `join` ?**
Non. Elle ne crée pas de label ici : elle reprend `voisins[0]`, qui appartient déjà au groupe.

**Après `join(3,2)`, pourquoi la case actuelle garde-t-elle 3 alors que le chef peut être un autre label ?**
Un label n'a pas besoin d'être le chef. La passe 2 retrouve le chef avec `find`.

### Sur les outils

**Pourquoi `find` et `join` reçoivent-ils `parent` ?**
`parent` est créé à l'intérieur de `ccl_deux_passes` : ce n'est pas une variable globale. Python ne copie pas la liste lors de l'appel, donc une modification faite dans la fonction est visible après.

```python
parent = [0, 1, 2]
join_naif(parent, 1, 2)
print(parent)          # [0, 1, 1]
```

**Pourquoi `join` prend-il deux labels ?**
Une fusion concerne deux groupes. `find` ne cherche le chef que d'un seul label.

**Que signifie le `True` / `False` renvoyé par `join` ?**
`True` : deux groupes ont été fusionnés. `False` : c'était déjà le même. `ccl_deux_passes` n'utilise pas cette valeur ; le comptage ligne par ligne l'utilise pour son compteur.

**`join` accepte-t-il des labels qui ne sont pas chefs ?**
Oui : il commence par chercher leurs chefs avec `find`.

**Pourquoi la case 0 de `parent` ?**
0 représente le fond. Cette case inutilisée permet au label `l` d'être à l'indice `l`.

**Pourquoi vérifier les limites avant de lire un voisin ?**
En Python, `liste[-1]` désigne le dernier élément. Sans la vérification, un pixel du bord gauche pourrait prendre pour voisin un pixel du bord droit, **sans erreur affichée**.

**Pourquoi ne pas écrire `[[0] * w] * h` ?**
Toutes les lignes désigneraient la même liste : modifier une ligne les modifierait toutes.

### Sur les choix : pourquoi ceci et pas cela ?

**Pourquoi des listes et pas NumPy ?**
NumPy est rapide quand **une seule opération remplace toute la boucle** : `np.sum(tableau)` fait la boucle en C. Notre code n'est pas dans ce cas :
- en passe 1, le label d'un pixel dépend de ceux qu'on **vient d'écrire** ;
- `find` suit `parent[x]` **un élément à la fois**, et `parent` change en cours de route.

Nous ne voyons pas de façon simple de remplacer ces boucles par des opérations NumPy. Or, lire ou écrire les cases d'un tableau NumPy une par une depuis Python est généralement **plus lent** qu'avec une liste.

Mesures sur une image aléatoire 1000 × 1000 (environ 50 % de 1, 8-connexité, meilleur de 5 essais) :

| Variante | Temps |
|---|---|
| Tout en listes (code actuel) | **1,07 s** |
| Image en NumPy | 1,25 s |
| `labels` en NumPy, avec `tolist()` à la fin | 2,75 s |
| Image et `labels` en NumPy, avec `tolist()` à la fin | 3,21 s |

Les quatre variantes donnent le même résultat. Les mêmes boucles ont été gardées, et `parent` et `rang` sont restés des listes. Pour l'image en NumPy, un petit objet intermédiaire donnait au code accès au tableau, ce qui ajoute un léger surcoût à cette variante. Les temps dépendent de la machine.

**NumPy ne prend-il pas moins de mémoire ?**
Si. Pour une grille 1000 × 1000 :

| Grille | Mémoire mesurée |
|---|---|
| Liste de listes | environ 8,1 Mo |
| NumPy `int64` (ce que donne `dtype=int` sur notre machine) | environ 8 Mo |
| NumPy `int32` | environ 4 Mo |
| NumPy `uint8` (valeurs de 0 à 255 : suffit pour l'image, pas pour les labels) | environ 1 Mo |

Le gain dépend donc du type choisi. Il reste constant par case : la mémoire est toujours en O(h × w). La grille de listes mesurée ne contient que des références à des entiers partagés ou déjà créés ; une liste contenant beaucoup de grands entiers distincts prendrait davantage.

**« NumPy est 10 fois plus rapide », non ?**
C'est vrai pour des calculs **vectorisés**, par exemple additionner tout un tableau avec `np.sum`. Ce résultat ne se transpose pas à une boucle Python qui accède aux cases une par une. La bonne question est : « notre boucle peut-elle être remplacée par une opération NumPy ? »

**Alors, où NumPy serait-il utile ?**
Pour créer ou manipuler de grandes images de test, en dehors de l'algorithme. Notre code attendrait alors des listes (`tableau.tolist()`) pour garder les performances mesurées.

**Peut-on quand même utiliser `np.zeros` pour `labels` ?**
Oui, avec trois changements :

```python
import numpy as np                              # en haut du fichier
labels = np.zeros((h, w), dtype=int)            # à la place de la création
return labels.tolist(), len(nouveau_label)      # à la place du return
```

- `dtype=int` : sans lui, les valeurs seraient des décimaux.
- `tolist()` : pour renvoyer des listes comme maintenant. Sans lui, la comparaison `labels == ATTENDU` donnerait généralement un tableau de booléens au lieu d'un seul `True` ou `False`.
- Cela ajoute une dépendance, et dans nos mesures le code devient plus lent.

Il faut aussi vérifier que le sujet autorise NumPy.

**Pourquoi ne pas utiliser `scipy.ndimage.label`, qui fait déjà du CCL ?**
C'est un bon choix pour utiliser le CCL dans une application. Mais il remplace l'algorithme : on ne montrerait plus l'Union-Find ni la différence entre les versions naïve et optimisée.

**Pourquoi l'Union-Find et pas un DFS ou un BFS ?**
Les deux méthodes sont correctes. Il ne faut pas dire que l'Union-Find est meilleur partout :

| | DFS / BFS | Union-Find |
|---|---|---|
| Temps | O(N) | O(N·α(N)) en version optimisée |
| Mémoire pour la grille étiquetée | O(N) | O(N) |
| Compter en lisant ligne par ligne | pas avec le parcours classique, qui peut aller dans toutes les directions | possible, en O(min(h, w)) de mémoire en plus de l'image |

En théorie, le DFS/BFS n'est donc pas plus lent. L'intérêt de l'Union-Find est de pouvoir fusionner des groupes au fil d'une lecture dans l'ordre. Nous n'avons pas comparé leurs temps. Dans nos tests, un BFS sert de **référence** pour vérifier le nombre d'objets.

**Pourquoi un Union-Find sur les labels et pas directement sur les pixels ?**
Les deux sont possibles. Avec les pixels, `parent` aurait une case par pixel (N cases). Avec les labels, il n'a qu'une case par label créé, plus la case 0 : des pixels qui copient un label n'ajoutent rien. En contrepartie, il faut la grille `labels` et la passe 2.

**Combien de labels peut-on créer au maximum ?**

| Connexité | Maximum | Raison |
|---|---|---|
| 4 | `(h*w + 1) // 2` (damier) | deux pixels qui se touchent par un côté ne peuvent pas **tous les deux** créer un label |
| 8 | `((h+1)//2) * ((w+1)//2)` | même raison, diagonales comprises : au plus un label par bloc 2 × 2 |

Le second pixel voit toujours le premier parmi ses voisins déjà lus. Nous avons vérifié ces deux maximums sur toutes les images jusqu'à 4 × 4. La taille de `parent` reste donc en O(h × w).

**Pourquoi `parent` est-il une liste, et pas un dictionnaire ou une classe `Noeud` ?**
Les labels sont des entiers consécutifs (1, 2, 3...). Ils servent directement d'indices : `parent[l]`. Un dictionnaire ou des objets fonctionneraient, mais n'apporteraient rien ici. `nouveau_label` est un dictionnaire parce que les numéros des chefs peuvent avoir des trous.

**Pourquoi l'union par rang et pas par taille ?**
Les deux conviennent et donnent la même borne : O(log n) seules, O(α(n)) amorti avec la compression. L'union par taille mémorise le nombre de labels de chaque groupe et accroche le plus petit sous le plus grand. Nous avons choisi le rang.

**Pourquoi `voisins` est-il une liste et pas un `set` ?**
Avec une liste, on peut prendre `voisins[0]`, ce qu'un `set` ne permet pas. Elle contient au plus 4 éléments, et les doublons sont sans danger : `join` renvoie simplement `False`.

**Pourquoi un dictionnaire `VOISINS_PRECEDENTS` plutôt que des `if` pour chaque voisin ?**
La même boucle sert pour la 4- et la 8-connexité. Seule la liste de déplacements change, et les clés du dictionnaire servent aussi à refuser une connexité invalide.

### Sur les optimisations

**Peut-on supprimer `rang` ?**
Oui, à condition d'adapter `join_optimise` pour toujours accrocher `rb` sous `ra`. Les objets trouvés resteraient les mêmes, mais on perdrait la protection contre les arbres qui grandissent inutilement.

**La compression ne suffit-elle pas ?**
Elle raccourcit les chemins **déjà parcourus**. Le rang évite de les allonger **au moment de la fusion**. Les deux se complètent, et c'est leur combinaison qui donne O(α(n)).

**Pourquoi `find_optimise` n'est-il pas récursif ?**
Une version récursive pourrait provoquer une `RecursionError` sur une très longue chaîne. Les boucles n'ont pas ce problème.

**Les deux versions donnent-elles le même résultat ?**
Oui, dans les tests sur images aléatoires, elles donnent exactement les mêmes labels. Les chefs peuvent être différents, mais les membres des groupes sont les mêmes, et la passe 2 numérote les objets dans l'ordre de lecture.

**La version optimisée est-elle toujours plus rapide ?**
Non. Sur le peigne, les temps mesurés étaient égaux. Sur l'image aléatoire 800 × 800, elle était environ 94 fois plus rapide.

**Pourquoi garder la version naïve ?**
Elle sert de point de comparaison : elle montre ce qu'apportent les optimisations.

### Sur le comptage et les tests

**Le comptage ligne par ligne remplace-t-il le CCL ?**
Seulement si on a besoin du **nombre** d'objets. Si le sujet demande l'image étiquetée, non.

**Son économie de mémoire inclut-elle l'image ?**
Non. L'image est déjà entièrement chargée ; l'économie porte sur la mémoire de travail en plus.

**Comment sait-on que le code est correct ?**
`test_union_find.py` vérifie des cas précis (exemple du sujet, image vide, damier, forme en U, diagonale...) et compare les résultats à un parcours en largeur (BFS) sur des images aléatoires. Pour le CCL, cette comparaison porte sur le **nombre** d'objets, et les labels des deux versions sont comparés entre eux. Des tests réussis augmentent la confiance, mais ne sont pas une preuve.

> **Attention :** tant que le comptage ligne par ligne reste en commentaire, `test_union_find.py` ne se lance pas (`ImportError`), car il l'importe encore à la ligne 8, même si ses vérifications sont commentées. La démonstration `python union_find.py` n'est pas concernée. Avec la fonction réactivée temporairement en mémoire, les 12 tests actifs réussissent (le test `test_ligne_par_ligne` est commenté).

---

## 13. Résumé en une minute

1. **But :** donner un même numéro à tous les pixels d'un objet.
2. **Passe 1 :** pour chaque pixel objet, regarder les voisins déjà lus. Aucun label : en créer un. Sinon : en copier un et réunir les autres avec `join`.
3. **Passe 2 :** `find` donne le chef de chaque label, et `nouveau_label` numérote les chefs 1, 2, 3...
4. **Union par rang :** limite la croissance des arbres.
5. **Compression de chemin :** raccourcit les chemins parcourus.
6. **Résultat :** presque linéaire avec les deux optimisations, O(N·α(N)).
