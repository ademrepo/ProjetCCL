"""
Etiquetage des composantes connexes (CCL) par Union-Find.

Image binaire : liste de listes de 0/1 (0 = fond, 1 = objet).
Resultat : (labels, nombre) ou
    - labels a les memes dimensions que l'image,
    - le fond garde le label 0,
    - les composantes sont numerotees 1..k dans l'ordre ou on les
      rencontre en parcourant l'image ligne par ligne (comme l'exemple du sujet).

Deux versions :
    - ccl_union_find_naif : Find sans compression, Union sans critere.
    - ccl_union_find      : Find avec compression de chemin + Union par rang.
    + compter_composantes_ligne_par_ligne : comptage seul, memoire O(min(h, w)).

Algorithme en deux passes :
    1) On parcourt l'image. Pour chaque pixel objet, on regarde ses voisins
       DEJA traites (gauche, haut ; + haut-gauche, haut-droite en 8-connexite).
       - aucun voisin etiquete -> nouveau label provisoire
       - sinon on prend le label d'un voisin et on fusionne (Union) tous
         les labels voisins, car ils appartiennent a la meme composante.
    2) On remplace chaque label provisoire par son representant (Find),
       puis on renumerote les representants en 1..k.
"""


# ----------------------------------------------------------------------
# Union-Find naif
# ----------------------------------------------------------------------

def find_naif(parent, x):
    """Remonte jusqu'a la racine. Cout O(hauteur de l'arbre), pire cas O(n)."""
    while parent[x] != x:
        x = parent[x]
    return x


def join_naif(parent, a, b):
    """Accroche la racine de b sous la racine de a (sans critere).
    Renvoie True si deux ensembles ont ete fusionnes, False s'ils etaient
    deja le meme ensemble."""
    ra = find_naif(parent, a)
    rb = find_naif(parent, b)
    if ra == rb:
        return False
    parent[rb] = ra
    return True


# ----------------------------------------------------------------------
# Union-Find optimise : compression de chemin + union par rang
# ----------------------------------------------------------------------

def find_optimise(parent, x):
    """Find iteratif en deux passes (pas de recursion : pas de RecursionError
    sur les grosses images).
        1) on remonte jusqu'a la racine ;
        2) on repasse sur le chemin et on fait pointer chaque noeud
           directement vers la racine (compression de chemin complete).
    Avec l'union par rang : cout amorti O(alpha(n)), quasi constant."""
    racine = x
    while parent[racine] != racine:          # passe 1 : trouver la racine
        racine = parent[racine]
    while parent[x] != racine:               # passe 2 : compresser le chemin
        suivant = parent[x]
        parent[x] = racine
        x = suivant
    return racine


def join_optimise(parent, rang, a, b):
    """Accroche l'arbre le moins haut sous le plus haut (union par rang).
    Renvoie True si deux ensembles ont ete fusionnes, False s'ils etaient
    deja le meme ensemble (racines egales)."""
    ra = find_optimise(parent, a)
    rb = find_optimise(parent, b)
    if ra == rb:
        return False
    if rang[ra] < rang[rb]:
        parent[ra] = rb
    elif rang[ra] > rang[rb]:
        parent[rb] = ra
    else:
        parent[rb] = ra
        rang[ra] += 1
    return True


# ----------------------------------------------------------------------
# Voisins deja traites selon la connexite
# ----------------------------------------------------------------------

VOISINS_PRECEDENTS = {
    4: [(0, -1), (-1, 0)],                       # gauche, haut
    8: [(0, -1), (-1, -1), (-1, 0), (-1, 1)],    # + haut-gauche, haut-droite
}


# ----------------------------------------------------------------------
# Algorithme CCL en deux passes
# ----------------------------------------------------------------------

def ccl_deux_passes(image, connectivity=4, optimise=True):
    if connectivity not in VOISINS_PRECEDENTS:
        raise ValueError("connectivity doit valoir 4 ou 8")

    # dimensions de l'image
    h = len(image)
    w = len(image[0]) if h > 0 else 0

    # grille des labels, de la meme taille que l'image, remplie de 0
    labels = []
    for i in range(h):
        ligne = [0] * w
        labels.append(ligne)


    decalages = VOISINS_PRECEDENTS[connectivity]

    # parent[l] = parent du label l ; la case 0 (fond) n'est pas utilisee
    parent = [0]
    rang = [0]
    prochain_label = 1

    # ---------- Passe 1 : labels provisoires + equivalences ----------
    for i in range(h):
        for j in range(w):
            if image[i][j] == 0:
                continue

            # labels des voisins deja traites
            voisins = []
            for di, dj in decalages:
                ni = i + di
                nj = j + dj
                # bounds check
                if ni >= 0 and ni < h and nj >= 0 and nj < w:
                    if labels[ni][nj] != 0:
                        voisins.append(labels[ni][nj])

            if len(voisins) == 0:
                # nouvelle composante
                labels[i][j] = prochain_label
                parent.append(prochain_label)
                rang.append(0)
                prochain_label += 1
            else:
                labels[i][j] = voisins[0]
                # on reunit le premier voisin avec chacun des suivants
                # (on commence a l'indice 1, le deuxieme voisin)
                for k in range(1, len(voisins)):
                    if optimise:
                        join_optimise(parent, rang, voisins[0], voisins[k])
                    else:
                        join_naif(parent, voisins[0], voisins[k])

    # ---------- Passe 2 : remplacer par le representant ----------
    # On renumerote les representants 1..k dans l'ordre de premiere apparition.
    nouveau_label = {}
    for i in range(h):
        for j in range(w):
            l = labels[i][j]
            if l == 0:
                continue
            if optimise:
                racine = find_optimise(parent, l)
            else:
                racine = find_naif(parent, l)
            if racine not in nouveau_label:
                nouveau_label[racine] = len(nouveau_label) + 1
            labels[i][j] = nouveau_label[racine]

    return labels, len(nouveau_label)


def ccl_union_find_naif(image, connectivity=4):
    """CCL Union-Find sans optimisation."""
    return ccl_deux_passes(image, connectivity, optimise=False)


def ccl_union_find(image, connectivity=4):
    """CCL Union-Find avec compression de chemin et union par rang."""
    return ccl_deux_passes(image, connectivity, optimise=True)


# ----------------------------------------------------------------------
# Comptage ligne par ligne : memoire O(min(h, w))
# ----------------------------------------------------------------------
#
#def compter_composantes_ligne_par_ligne(image, connectivity=4):
#    """Compte les composantes sans garder le tableau complet des labels.
#
#    On ne garde que les labels de la ligne precedente et un Union-Find
#    renumerote a chaque ligne (au plus w//2 + 1 labels vivants). On parcourt
#    l'image dans le sens de sa plus petite dimension (lignes ou colonnes ;
#    la 4- et la 8-connexite sont symetriques par transposition), donc la
#    memoire supplementaire est O(min(h, w)) au lieu de O(h * w).
#
#    Nombre de composantes = labels crees - unions reussies (chaque union qui
#    renvoie True fait disparaitre exactement un ensemble)."""
#    if connectivity not in VOISINS_PRECEDENTS:
#        raise ValueError("connectivity doit valoir 4 ou 8")
#
#    # dimensions de l'image
#    h = len(image)
#    if h > 0:
#        w = len(image[0])
#    else:
#        w = 0
#    if h == 0 or w == 0:
#        return 0
#
#    # on choisit le sens du parcours pour avoir les lignes les plus courtes
#    if w <= h:
#        # on balaie les lignes de l'image
#        par_colonnes = False
#        nb_lignes = h
#        largeur = w
#    else:
#        # on balaie les colonnes : chaque colonne est traitee comme une ligne
#        par_colonnes = True
#        nb_lignes = w
#        largeur = h
#
#    # decalages de colonne des voisins situes sur la ligne du dessus (di == -1)
#    decalages_haut = []
#    for di, dj in VOISINS_PRECEDENTS[connectivity]:
#        if di == -1:
#            decalages_haut.append(dj)
#
#    precedente = [0] * largeur       # labels compacts de la ligne precedente
#    parent = [0]
#    rang = [0]
#    composantes = 0
#
#    for i in range(nb_lignes):
#        courante = [0] * largeur
#        for j in range(largeur):
#            # lecture du pixel selon le sens du parcours
#            if par_colonnes:
#                valeur = image[j][i]
#            else:
#                valeur = image[i][j]
#            if valeur == 0:
#                continue
#
#            voisins = []
#            # voisin de gauche
#            if j > 0:
#                if courante[j - 1] != 0:
#                    voisins.append(courante[j - 1])
#            # voisins de la ligne du dessus
#            for dj in decalages_haut:
#                nj = j + dj
#                if nj >= 0 and nj < largeur:
#                    if precedente[nj] != 0:
#                        voisins.append(precedente[nj])
#
#            if len(voisins) == 0:
#                # nouvelle composante
#                nouveau = len(parent)
#                parent.append(nouveau)
#                rang.append(0)
#                courante[j] = nouveau
#                composantes += 1
#            else:
#                courante[j] = voisins[0]
#                for k in range(1, len(voisins)):
#                    fusion = join_optimise(parent, rang, voisins[0], voisins[k])
#                    if fusion:
#                        composantes -= 1
#
#        # renumerotation compacte : la ligne courante ne garde que des
#        # labels 1..k avec k <= largeur // 2 + 1, et on repart d'un UF neuf
#        compact = {}
#        for j in range(largeur):
#            if courante[j] != 0:
#                r = find_optimise(parent, courante[j])
#                if r not in compact:
#                    compact[r] = len(compact) + 1
#                courante[j] = compact[r]
#
#        taille = len(compact) + 1        # +1 pour la case 0 (fond)
#        parent = list(range(taille))     # chaque label est son propre parent
#        rang = [0] * taille
#        precedente = courante
#
#    return composantes


# ----------------------------------------------------------------------
# Petit exemple : python union_find.py
# ----------------------------------------------------------------------

if __name__ == "__main__":
    I = [
        [1, 1, 0, 0, 1, 0],
        [1, 0, 0, 1, 1, 0],
        [0, 0, 0, 0, 0, 0],
        [1, 1, 0, 1, 0, 0],
        [0, 1, 0, 1, 1, 0],
    ]
    for c in (4, 8):
        L, k = ccl_union_find(I, c)
        print(f"{c}-connexite : {k} composantes")
        for ligne in L:
            print(ligne)
