"""Fusion de deux Pokémon (le cœur de l'application).

Deux approches complémentaires :
- mélange par transparence : les deux illustrations superposées ;
- échange de palettes : le Pokémon A recoloré avec les couleurs du B.

Plus la « fiche » du Pokémon fusionné : nom, types, poids... dérivés
des données des deux parents. Les noms en mot-valisé sont générés par
l'agent rédacteur (LLM) ; fusion.py fournit la fusion des données.
"""

import numpy as np
from PIL import Image

from scripts.couleurs import couleurs_principales


# ---------------------------------------------------------------- images

def fusion_blend(chemin_a, chemin_b, alpha=0.5):
    """Superpose les deux illustrations : alpha=0.5 donne un demi-mi-mi-mange.

    Renvoie une image PIL de la taille du premier parent.
    """
    im_a = Image.open(chemin_a).convert("RGBA")
    im_b = Image.open(chemin_b).convert("RGBA").resize(im_a.size)
    return Image.blend(im_a, im_b, alpha)


def fusion_palette(chemin_dominateur, chemin_donneur, k=3):
    """Recolore le Pokémon dominateur avec la palette du donneur.

    Chaque pixel est remplacé par la couleur principale la plus proche
    dans la palette du donneur : la silhouette du premier, les couleurs
    du second. C'est la distance RGB qui décide du remplacement.
    """
    pixels = np.asarray(Image.open(chemin_dominateur).convert("RGB"))
    palette = np.array(couleurs_principales(chemin_donneur, k=k), dtype=int)

    aplati = pixels.reshape(-1, 3)
    # distance de chaque pixel à chaque couleur de la palette
    distances = np.linalg.norm(aplati[:, None, :] - palette[None, :, :], axis=2)
    proches = distances.argmin(axis=1)                    # l'index de la couleur la plus proche
    resultat = palette[proches].reshape(pixels.shape).astype(np.uint8)

    # on garde la transparence de l'illustration d'origine (les bords propres)
    alpha = np.asarray(Image.open(chemin_dominateur).convert("RGBA"))[..., 3]
    image = np.dstack([resultat, alpha])
    return Image.fromarray(image, "RGBA")


# ---------------------------------------------------------------- données

def fusion_fiche(ligne_a, ligne_b):
    """La fiche du Pokémon fusionné à partir des lignes des deux parents.

    ligne_a, ligne_b : deux lignes du DataFrame (Series).
    """
    # l'union des types, sans doublon, dans l'ordre d'apparition
    types = []
    for t in str(ligne_a["type"]).split("/") + str(ligne_b["type"]).split("/"):
        if t not in types:
            types.append(t)

    # les stats numériques : la moyenne des deux parents
    def moyenne(colonne):
        return round((float(ligne_a[colonne]) + float(ligne_b[colonne])) / 2, 1)

    # la génération : la plus récente des deux
    generation = max(int(ligne_a["generation"]), int(ligne_b["generation"]))

    return {
        "nom": None,                  # généré par l'agent rédacteur (mot-valisé)
        "types": types[:2],           # un Pokémon a au plus 2 types
        "generation": generation,
        "taille_m": moyenne("taille_m"),
        "poids_kg": moyenne("poids_kg"),
        "parents": (ligne_a["nom"], ligne_b["nom"]),
    }


def fusionner(ligne_a, ligne_b, methode="palette", alpha=0.5):
    """Fusion complète de deux Pokémon : image + fiche.

    methode : 'palette' (le A recoloré avec les couleurs du B)
              ou 'blend' (transparence 50/50)
    """
    if methode == "blend":
        image = fusion_blend(ligne_a["image"], ligne_b["image"], alpha)
    else:
        image = fusion_palette(ligne_a["image"], ligne_b["image"])

    fiche = fusion_fiche(ligne_a, ligne_b)
    fiche["image"] = image
    return fiche
