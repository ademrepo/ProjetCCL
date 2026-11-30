"""Elements partages par les modules du package : voisinages et validation."""

# Tous les voisins d'un pixel (DFS, propagation, verificateur).
# L'ordre compte : c'est l'ordre de parcours des algorithmes.
VOISINS_4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
VOISINS_8 = VOISINS_4 + [(-1, -1), (-1, 1), (1, -1), (1, 1)]

# Voisins deja traites lors d'un balayage ligne par ligne (Union-Find).
VOISINS_PRECEDENTS = {
    4: [(0, -1), (-1, 0)],                       # gauche, haut
    8: [(0, -1), (-1, -1), (-1, 0), (-1, 1)],    # + haut-gauche, haut-droite
}


def valider_image_binaire(image):
    """Leve ValueError si l'image n'est pas une image binaire rectangulaire :
    une liste de lignes de meme longueur ne contenant que les entiers 0 et 1.

    Les algorithmes ne l'appellent pas (l'enonce garantit une image 0/1) :
    elle sert au verificateur et aux tests, et n'est jamais chronometree.
    """
    if not isinstance(image, list) or not all(isinstance(ligne, list) for ligne in image):
        raise ValueError("l'image doit etre une liste de listes")
    largeur = len(image[0]) if image else 0
    for i, ligne in enumerate(image):
        if len(ligne) != largeur:
            raise ValueError(f"la ligne {i} a {len(ligne)} pixels au lieu de {largeur}")
        for j, valeur in enumerate(ligne):
            if not isinstance(valeur, int) or valeur not in (0, 1):
                raise ValueError(f"le pixel ({i},{j}) vaut {valeur!r} : seuls 0 et 1 sont acceptes")
