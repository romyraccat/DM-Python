"""Accès aux données : la porte unique vers le DataFrame des Pokémon.

Tout ce qui lit ou écrit les données passe par ici : l'interface
Streamlit comme les agents. Le DataFrame est chargé une seule
fois puis gardé en mémoire (cache).

Attention au format CSV : les listes (la colonne couleurs) y sont
stockées en texte et reconverties à la lecture.
"""

import ast

import pandas as pd

from scripts.scraping import DATA
from scripts.fiches import charger_ou_construire
from scripts.couleurs import ajouter_couleurs

CHEMIN_CSV = DATA / "pokemon.csv"

_cache_df = None


def df():
    """Le DataFrame complet (60 Pokémon, avec les couleurs), chargé une fois."""
    global _cache_df
    if _cache_df is None:
        _cache_df = charger_ou_construire(CHEMIN_CSV)
        if "couleurs" not in _cache_df.columns:
            _cache_df = ajouter_couleurs(_cache_df)
        elif isinstance(_cache_df["couleurs"].iloc[0], str):
            # relu depuis le CSV : les listes sont du texte, on les reconvertit
            _cache_df["couleurs"] = _cache_df["couleurs"].apply(ast.literal_eval)
    return _cache_df


def pokemon(nom):
    """La ligne d'un Pokémon par son nom ; None s'il n'existe pas."""
    ligne = df()[df()["nom"].str.lower() == nom.lower()]
    return ligne.iloc[0] if len(ligne) else None


def noms():
    """La liste des noms, pour remplir les menus de l'interface."""
    return sorted(df()["nom"].tolist())


def sauvegarder_csv(chemin=CHEMIN_CSV):
    """Écrit le DataFrame courant dans le CSV (bouton de l'interface)."""
    df().to_csv(chemin, index=False)
    return chemin
