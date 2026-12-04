"""Etiquetage des composantes connexes (CCL) d'une image binaire.

Interface commune a tous les algorithmes de ALGORITHMS :

    f(image, connectivity=4) -> (labels, nb_composantes)

    - image : liste de listes de 0/1 (0 = fond, 1 = objet) ;
    - labels : memes dimensions que l'image, fond a 0, composantes
      numerotees 1..k dans l'ordre de parcours ligne par ligne.

Pour ajouter un algorithme : ecrire la fonction, puis l'enregistrer dans
ALGORITHMS. Les tests croises et le benchmark le prennent en compte seuls.
"""
from .common import valider_image_binaire
from .dfs import dfs_aplati, dfs_iteratif, dfs_marquage, dfs_recursif
from .label_propagation import propagation
from .union_find import (ccl_union_find, ccl_union_find_naif,
                         compter_composantes_ligne_par_ligne)
from .verifier import verifier


# Adaptateurs : les DFS et la propagation nomment leur parametre "connexite".

def _dfs_iteratif(image, connectivity=4):
    return dfs_iteratif(image, connectivity)


def _dfs_recursif(image, connectivity=4):
    return dfs_recursif(image, connectivity)


def _dfs_aplati(image, connectivity=4):
    return dfs_aplati(image, connectivity)


def _dfs_marquage(image, connectivity=4):
    return dfs_marquage(image, connectivity)


def _propagation(image, connectivity=4):
    return propagation(image, connectivity)


ALGORITHMS = {
    "dfs_iteratif": _dfs_iteratif,
    "dfs_recursif": _dfs_recursif,
    "dfs_aplati": _dfs_aplati,
    "dfs_marquage": _dfs_marquage,
    "union_find_naif": ccl_union_find_naif,
    "union_find": ccl_union_find,
    "propagation": _propagation,
}

__all__ = ["ALGORITHMS", "valider_image_binaire", "verifier",
           "compter_composantes_ligne_par_ligne"]
