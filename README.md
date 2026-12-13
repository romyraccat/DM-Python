# Fusiondex : un Pokédex agentique

Ce projet est un devoir maison Python qui scrape un échantillon de Pokémon
depuis pokemondb.net, analyse leurs données et leurs couleurs, et propose
une application web de fusion : la silhouette d'un Pokémon prend les
couleurs d'un autre. Autour des scripts, une structure d'agents à base de
LLM (scrappeur, analyste, illustrateur, fusionneur, rédacteur) illustre le
dialogue entre code déterministe et IA générative.

## Lancer le projet

Le projet utilise [uv](https://docs.astral.sh/uv/) : les dépendances sont
déclarées dans `pyproject.toml` et verrouillées dans `uv.lock`.

    uv sync                      # installe l'environnement exact
    cp .env.example .env         # puis remplir MISTRAL_API_KEY dedans
    uv run streamlit run fusiondex.py

Sans clé API, l'application fonctionne quand même : la fusion est calculée
par les scripts, seul le nom du Pokémon fusionné reste le nom par défaut.

## Ce que fait l'application

1. elle charge (ou scrape) un échantillon de 60 Pokémon bien répartis
   sur les générations, avec leurs images ;
2. l'utilisateur choisit deux Pokémon et un traitement visuel ;
3. la fusion est **entièrement calculée par les scripts** : échange de
   palettes ou superposition, moyennes des tailles et poids, union des
   types, parents mémorisés dans la fiche ;
4. un agent LLM (le rédacteur) invente uniquement le nom et la
   description du Pokémon fusionné ;
5. le résultat s'affiche comme une fiche de jeu vidéo, exportable en CSV.

## Organisation du dépôt

    fusiondex.py        l'interface Streamlit (l'application complète)
    scripts/            les modules métier, 100 % déterministes
      scraping.py       scraper l'échantillon, télécharger les images
      fiches.py         nettoyer les données, remplir le CSV
      couleurs.py       extraire et manipuler les palettes
      fusion.py         fusionner deux Pokémon (image + fiche)
      data.py           la porte unique d'accès aux données
    agents/
      agent.py          le moteur commun des agents (un LLM + un skill)
      skills/           un fichier de consignes par agent (skill-*.md)
      README.md         la description de la structure agentique
    DATA/                les données scrapées (CSV, images)
    dm_python_s1.ipynb  le notebook d'analyse du DM

## Le choix de conception central : le LLM ne fait pas le boulot

Tout le travail algorithmique (scraping, extraction de couleurs, fusion,
statistiques) est fait par des scripts Python classiques, écrits à la main
et testés dans le notebook. Les agents à base de LLM ne remplacent ces
scripts : ils les **orchestrent et les habillent**. Chaque skill interdit
explicitement à son agent de créer du code ou de recalculer ce que les
scripts savent faire. Le seul texte inventé par une IA dans tout le projet
est le nom et la description du Pokémon fusionné, générés à partir d'une
fiche déjà complète.

La justification complète de chaque agent (pourquoi un LLM ici et pas un
simple script ?) se trouve dans [agents/README.md](agents/README.md).

## Sécurité

La clé API est lue dans la variable d'environnement `MISTRAL_API_KEY`
(fichier `.env`, exclu du dépôt par `.gitignore`). Elle n'apparaît dans
aucun fichier versionné.

## Tuto pour ouvrir l'application

Lancer depuis le terminal : uv run streamlit run fusiondex.py
