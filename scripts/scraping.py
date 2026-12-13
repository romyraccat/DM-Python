"""Scraping de pokemondb.net : pages, liste des Pokémon, images.

Chaque fonction est celle validée dans le notebook du DM (exercices 1 à 6),
mise en module pour être appelée par les agents ou l'interface Streamlit.
"""

import time
from pathlib import Path
from urllib.parse import urljoin

import numpy as np
import requests
from bs4 import BeautifulSoup
from PIL import Image

# Racine du projet : le dossier parent de scripts/, où vit DATA/
RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "DATA"

SITE = "https://pokemondb.net"
ENTETE = {"User-Agent": "RomyR"}
PAUSE = 2  # pause entre requêtes, cf robots.txt


def demander(url, stream=False):
    """Télécharge une URL avec politesse ; renvoie la réponse ou None si échec."""
    time.sleep(PAUSE)
    r = requests.get(url, headers=ENTETE, timeout=5, stream=stream)
    if r.status_code != 200:
        print(f"Échec : {url} (code {r.status_code})")
        return None
    return r


def recuperer_page(url, chemin):
    """Récupère une page HTML avec cache disque : rien ne se télécharge deux fois."""
    chemin = Path(chemin)
    if chemin.exists():
        return chemin.read_text(encoding="utf-8")
    r = demander(url)
    if r is None:
        return None
    chemin.write_text(r.text, encoding="utf-8")
    return r.text


def liste_pokemon(chemin=DATA / "scripts_all.html", url=SITE + "/scripts/all"):
    """Les adresses des fiches Pokémon, dédoublonnées, depuis le tableau du Pokédex."""
    html = recuperer_page(url, chemin)
    if html is None:
        return []
    soup = BeautifulSoup(html, "html.parser")
    tableau = soup.find("table", id="scripts")
    adresses, vus = [], set()
    for a in tableau.find_all("a", href=True):
        if a["href"].startswith("/scripts/"):
            adresse = urljoin(SITE, a["href"])
            if adresse not in vus:
                vus.add(adresse)
                adresses.append(adresse)
    return adresses


def choisir(adresses, n):
    """Sélectionne n adresses bien réparties dans la liste."""
    positions = np.linspace(0, len(adresses) - 1, n).astype(int)
    uniques = sorted(set(positions))
    return [adresses[p] for p in uniques]


def page(url, dossier=DATA / "pages"):
    """Le soup d'une fiche Pokémon, mise en cache dans DATA/pages."""
    dossier.mkdir(parents=True, exist_ok=True)
    nom = url.rsplit("/", 1)[-1] + ".html"
    chemin = dossier / nom
    html = recuperer_page(url, chemin)
    if html is None:
        return None
    return BeautifulSoup(html, "html.parser")


def telecharger_image(soup, chemin, adresse=None):
    """Télécharge l'illustration d'une fiche, avec cache disque.
    
    adresse : l'URL source, si une pause est nécessaire (premier téléchargement).
    """
    chemin = Path(chemin)
    if chemin.exists():
        return str(chemin)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    image_tag = soup.find("main").find("img")
    adresse = adresse or urljoin(SITE, image_tag["src"])
    r = demander(adresse, stream=True)
    if r is None:
        return None
    r.raw.decode_content = True
    im = Image.open(r.raw)
    im.save(chemin, format="PNG")
    return str(chemin)


def scraper_echantillon(n=60, dossier_images=DATA / "images"):
    """Chaîne complète : liste, sélection de n Pokémon, fiches et images.

    C'est la fonction que l'agent scrapeur appelle : elle ne refait rien
    de ce qui est déjà sur le disque.
    """
    adresses = liste_pokemon()
    choisis = choisir(adresses, n)
    for adresse in choisis:
        soup = page(adresse)
        if soup is None:
            continue
        nom = adresse.rsplit("/", 1)[-1]
        telecharger_image(soup, dossier_images / f"{nom}.png", urljoin(SITE, f"/sprite/{nom}"))
    return choisis
