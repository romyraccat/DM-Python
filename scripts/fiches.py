"""Extraction des données d'une fiche Pokémon (exercices 7 à 9 du DM).

Chaque fiche HTML (cache DATA/pages) devient un dictionnaire avec les clés :
numero, nom, type, generation, taille_m, poids_kg, image, texte.
C'est la brique que l'agent analyste appelle pour construire le DataFrame.
"""

from pathlib import Path

import pandas as pd
from bs4 import BeautifulSoup

from scripts.scraping import DATA, SITE, page, telecharger_image


def extraire_type(soup):
    """Les types d'une fiche, joints par '/' : 'Grass/Poison' ou 'Fire'."""
    table = soup.find("table", class_="vitals-table")
    ligne_type = table.find("th", string=lambda s: s and "Type" in s)
    types = [a.get_text(strip=True)
             for a in ligne_type.find_next_sibling("td").find_all("a")]
    return "/".join(types)


def extraire_taille_poids(soup):
    """La taille en mètres et le poids en kilogrammes."""
    table = soup.find("table", class_="vitals-table")
    taille = poids = None
    for ligne in table.find_all("tr"):
        th = ligne.find("th")
        if th is None:
            continue
        texte = th.get_text(strip=True)
        td = ligne.find("td")
        if texte == "Height":
            taille = float(td.get_text(strip=True).split()[0])
        elif texte == "Weight":
            poids = float(td.get_text(strip=True).split()[0])
    return taille, poids


def extraire_generation(soup):
    """La génération d'une fiche, en nombre entier."""
    for tr in soup.find_all("tr"):
        th = tr.find("th")
        if th and "Generation" in th.get_text():
            td = tr.find("td").get_text(strip=True)
            for morceau in td.split():
                if morceau.isdigit():
                    return int(morceau)
    return None


def extraire_numero(soup):
    """Le numéro du Pokédex national."""
    table = soup.find("table", class_="vitals-table")
    ligne = table.find("th", string=lambda s: s and "National" in s)
    texte = ligne.find_next_sibling("td").get_text(strip=True)
    return int("".join(c for c in texte if c.isdigit()))


def extraire_fiche(soup, adresse, dossier_images=DATA / "images"):
    """Toutes les informations d'une fiche : un dictionnaire par Pokémon.

    soup : le soup de la page (cf. scripts.scraping.page)
    adresse : l'URL de la fiche
    """
    nom = adresse.rstrip("/").rsplit("/", 1)[-1]

    numero = extraire_numero(soup)
    taille_m, poids_kg = extraire_taille_poids(soup)
    type_ = extraire_type(soup)
    generation = extraire_generation(soup)

    image = telecharger_image(soup, dossier_images / f"{nom}.png")

    paragraphes = [p.get_text(strip=True) for p in soup.find("main").find_all("p")]
    texte = " ".join(p for p in paragraphes if p)

    return {
        "numero": numero,
        "nom": nom,
        "type": type_,
        "generation": generation,
        "taille_m": taille_m,
        "poids_kg": poids_kg,
        "image": image,
        "texte": texte,
    }


def construire_tableau(adresses, dossier_images=DATA / "images"):
    """Le DataFrame des Pokémon : une ligne par fiche extraite.

    Les fiches déjà en cache ne sont pas retéléchargées.
    """
    fiches = []
    for adresse in adresses:
        soup = page(adresse)
        if soup is None:
            continue
        fiches.append(extraire_fiche(soup, adresse, dossier_images))
    return pd.DataFrame(
        fiches,
        columns=["numero", "nom", "type", "generation",
                 "taille_m", "poids_kg", "image", "texte"],
    )


def charger_ou_construire(chemin_csv=DATA / "pokemon.csv", n=60):
    """Le DataFrame de l'échantillon : lu du CSV s'il existe, sinon reconstruit.

    C'est la porte d'entrée des agents et de l'interface : jamais de
    re-scraping inutile si les données sont déjà là.
    """
    chemin_csv = Path(chemin_csv)
    if chemin_csv.exists():
        return pd.read_csv(chemin_csv)
    from scripts.scraping import liste_pokemon, choisir
    adresses = liste_pokemon()
    df = construire_tableau(choisir(adresses, n))
    df.to_csv(chemin_csv, index=False)
    return df
