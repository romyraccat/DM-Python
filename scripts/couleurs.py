"""Analyse des couleurs des illustrations Pokémon (exercices 10 à 13 du DM).

La brique centrale est couleurs_principales : les k couleurs dominantes
d'une illustration, mutuellement éloignées. Les agents et l'interface
s'en servent pour extraire et afficher les palettes.
"""

import numpy as np
from PIL import Image

from scripts.scraping import DATA


def couleurs_principales(chemin, k=3, n=32, ecart=60, fond=240):
    """Les k couleurs principales d'une image, les plus fréquentes et distinctes.

    chemin : l'illustration (PNG en cache)
    k : nombre de couleurs à renvoyer
    n : granularité de la quantization (32 -> des groupes de 8 valeurs)
    ecart : distance RGB minimale entre deux couleurs retenues
    fond : les pixels presque blancs (le fond) sont ignorés
    """
    im = Image.open(chemin).convert("RGB")
    im = im.resize((100, 100))

    # quantization : chaque canal est regroupé par groupes de 256 // n valeurs
    petit = np.asarray(im) // (256 // n)
    couleurs, comptes = np.unique(petit.reshape(-1, 3), axis=0, return_counts=True)

    # tri par fréquence décroissante
    ordre = np.argsort(-comptes)
    couleurs = couleurs[ordre]

    retenues = []
    for couleur in couleurs:
        c = couleur.astype(int) * (256 // n) + (256 // n) // 2   # valeur centrale du groupe
        if c[0] > fond and c[1] > fond and c[2] > fond:          # fond presque blanc : ignoré
            continue
        if all(np.linalg.norm(c - g) > ecart for g in retenues):
            retenues.append(list(c))
        if len(retenues) == k:
            break
    return retenues


def ajouter_couleurs(df, k=3):
    """Ajoute la colonne couleurs au DataFrame : la palette de chaque Pokémon."""
    df = df.copy()
    df["couleurs"] = [couleurs_principales(chemin, k=k) for chemin in df["image"]]
    return df


def image_palette(couleurs):
    """Les couleurs en image affichable : un tableau (1, k, 3) pour imshow.

    Une 'image' de 1 pixel de haut, un pixel par couleur : c'est ce que
    matplotlib agrandit en pavés de couleur côte à côte (exercice 17).
    """
    return np.array([couleurs], dtype=np.uint8)
